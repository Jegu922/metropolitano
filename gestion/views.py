from django.contrib.auth import authenticate, get_user_model
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.authtoken.models import Token
from django.db.models import F
import random
from .models import Estaciones, Buses, Usuarios, RegistroAforo,AsignacionFlujo, RegistroAforo,Rutas, TramosRuta
from .serializers import (
    EstacionSerializer, BusSerializer, AlertaSerializer,
    RegisterSerializer, UserSerializer, RegistroAforoSerializer, AsignacionFlujoSerializer
)
from django.db.models import Count, Q, F
from django.core.cache import cache

User = get_user_model()

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer

class LoginView(APIView):
    def post(self, request):
        username = request.data.get('nombre_usuario')
        password = request.data.get('password')

        user = authenticate(username=username, password=password)

        if user:
            token, _ = Token.objects.get_or_create(user=user)
            return Response({
                'token': token.key,
                'user': UserSerializer(user).data
            })
        else:
            return Response(
                {'error': 'Credenciales inválidas'},
                status=status.HTTP_400_BAD_REQUEST
            )
def get_stations_with_aforo_queryset():

    return Estaciones.objects.annotate(
        entradas=Count('sensores__aforos', filter=Q(sensores__aforos__tipo_evento='Entrada')),
        salidas=Count('sensores__aforos', filter=Q(sensores__aforos__tipo_evento='Salida'))
    ).annotate(
        aforo_actual=F('entradas') - F('salidas')
    ).prefetch_related('sensores_set')

class MonitoreoDataView(generics.ListAPIView):
    queryset = get_stations_with_aforo_queryset()
    serializer_class = EstacionSerializer

class EventosRecientesView(generics.ListAPIView):

    queryset = RegistroAforo.objects.select_related('id_sensor__id_estacion').order_by('-timestamp_evento')[:6]
    serializer_class = RegistroAforoSerializer

class FlotaStatusView(generics.ListAPIView):
    queryset = Buses.objects.all()
    serializer_class = BusSerializer


class AlertasActivasView(APIView):

    def get(self, request, *args, **kwargs):
        stations_with_aforo = get_stations_with_aforo_queryset()
        
        active_alerts = []
        for station in stations_with_aforo:
            percentage = 0
            if station.capacidad_maxima > 0:
                percentage = round((station.aforo_actual / station.capacidad_maxima) * 100)

            if percentage >= 80: 
                active_alerts.append({
                    'level': 'ROJO', 'station': station.nombre_estacion, 'time': 'Ahora',
                    'message': f'Aforo al {percentage}%. Capacidad crítica superada.',
                    'actionText': 'Gestionar Alerta', 'color': 'red'
                })
            elif percentage >= 70: 
                active_alerts.append({
                    'level': 'AMARILLO', 'station': station.nombre_estacion, 'time': 'Ahora',
                    'message': f'Aforo al {percentage}%. Nivel de congestión moderado.',
                    'actionText': 'Monitorear', 'color': 'orange'
                })
        
        serializer = AlertaSerializer(active_alerts, many=True)
        return Response(serializer.data)


class DespachoDataView(APIView):

    def get(self, request, *args, **kwargs):
        available_buses = Buses.objects.filter(estado__in=['Inactivo', 'En Estacion'])
        bus_serializer = BusSerializer(available_buses, many=True)
        
        all_stations = Estaciones.objects.all()
        station_serializer = EstacionSerializer(all_stations, many=True)
        
        return Response({
            'availableBuses': bus_serializer.data,
            'stationList': station_serializer.data,
        })
    
class HistorialDecisionesView(generics.ListAPIView):
    queryset = AsignacionFlujo.objects.select_related('id_bus', 'id_estacion_origen').order_by('-timestamp_decision')
    serializer_class = AsignacionFlujoSerializer

def get_route_coordinates():
    return [ [-77.099414,-11.956949],[-77.098982,-11.957401],[-77.098614,-11.957739],[-77.098115,-11.958229],[-77.097847,-11.95851],[-77.097776,-11.958585],[-77.097714,-11.958644],[-77.097128,-11.959205],[-77.09706,-11.95927],[-77.097025,-11.959307],[-77.096997,-11.959334],[-77.096323,-11.959991],[-77.096195,-11.960115],[-77.095444,-11.960848],[-77.095064,-11.961237],[-77.094399,-11.96194],[-77.094136,-11.96222],[-77.094121,-11.962238],[-77.094067,-11.962297],[-77.093984,-11.962391],[-77.093642,-11.962779],[-77.093338,-11.963127],[-77.093299,-11.963168],[-77.093236,-11.963245],[-77.093036,-11.963491],[-77.092968,-11.963579],[-77.092755,-11.963863],[-77.092183,-11.964559],[-77.092136,-11.964617],[-77.092048,-11.964725],[-77.091618,-11.965254],[-77.091645,-11.965326],[-77.091673,-11.965346],[-77.091974,-11.965583],[-77.092261,-11.965864],[-77.092364,-11.965983],[-77.092005,-11.966306],[-77.091709,-11.966607],[-77.092194,-11.967085],[-77.092407,-11.96728],[-77.092533,-11.967401] ]

def tomar_decision_despacho():

    stations_with_aforo = get_stations_with_aforo_queryset()
    
    estacion_critica = None
    max_percentage = 0
    
    for station in stations_with_aforo:
        percentage = 0
        if station.capacidad_maxima > 0:
            percentage = (station.aforo_actual / station.capacidad_maxima) * 100
        
        if percentage > max_percentage:
            max_percentage = percentage
            estacion_critica = station

    if estacion_critica and max_percentage >= 70:
        bus_disponible = Buses.objects.filter(estado='Inactivo').first()
        
        if bus_disponible:
            pasajeros_a_recoger = min(estacion_critica.aforo_actual, 40) 
            
            AsignacionFlujo.objects.create(
                id_bus=bus_disponible,
                id_ruta_id=1, 
                id_estacion_origen=estacion_critica,
                pasajeros_a_recoger=pasajeros_a_recoger,
                estado_decision='Ejecutada'
            )
            
            bus_disponible.estado = 'En Ruta'
            bus_disponible.save()
            
            sensor_critico = estacion_critica.sensores_set.first()
            if sensor_critico:
                for _ in range(pasajeros_a_recoger):
                    RegistroAforo.objects.create(id_sensor=sensor_critico, tipo_evento='Salida')
            
            return f"Bus {bus_disponible.placa} despachado a {estacion_critica.nombre_estacion}"

    return "No se requiere despacho."

class IniciarSimulacionView(APIView):
    def post(self, request, *args, **kwargs):
        log_eventos = []
        
        bus_para_ruta = Buses.objects.filter(estado='Inactivo').first()
        ruta_principal = Rutas.objects.first()

        if bus_para_ruta and ruta_principal:
            cache.delete('simulation_plan')
            cache.delete('simulation_step')

            plan = simular_ruta_completa(bus_para_ruta, ruta_principal, log_eventos)
            
            cache.set('simulation_plan', plan, timeout=3600) 
            cache.set('simulation_step', 0, timeout=3600)   
        else:
            log_eventos.append("ERROR: No se encontró bus o ruta para la simulación.")

        return Response({'log': log_eventos}, status=status.HTTP_200_OK)

class BusLocationView(APIView):
    def get(self, request, *args, **kwargs):
        plan = cache.get('simulation_plan')
        if not plan:
            return Response([])

        current_step = cache.get('simulation_step', 0)
        
        bus_locations = []
        if current_step < len(plan['route_coords']):
            bus_locations.append({
                'placa': plan['bus_placa'],
                'coordinates': plan['route_coords'][current_step]
            })
            cache.set('simulation_step', current_step + 1)
        
        return Response(bus_locations)
 

def simular_ruta_completa(bus, ruta, log_eventos):

    pasajeros_a_bordo = 0
    paradas = TramosRuta.objects.filter(id_ruta=ruta).order_by('orden_parada')
    
    plan_de_ruta = {
        'bus_placa': bus.placa,
        'route_coords': get_route_coordinates(), #
    }

    log_eventos.append(f"INICIO DE RUTA: Bus {bus.placa} (Cap. {bus.capacidad_maxima_pasajeros}) planifica la ruta '{ruta.nombre_ruta}'.")

    for tramo in paradas:
        estacion_actual = tramo.id_estacion
        capacidad_disponible = bus.capacidad_maxima_pasajeros - pasajeros_a_bordo
        
        if capacidad_disponible <= 0:
            log_eventos.append(f"INFO en {estacion_actual.nombre_estacion}: Bus lleno. No se recogen pasajeros.")
            continue

        try:
            aforo_info = get_stations_with_aforo_queryset().get(id_estacion=estacion_actual.id_estacion)
            pasajeros_en_estacion = aforo_info.aforo_actual
        except Estaciones.DoesNotExist:
            log_eventos.append(f"ERROR: No se encontró información de aforo para {estacion_actual.nombre_estacion}.")
            continue

        if pasajeros_en_estacion <= 0:
            log_eventos.append(f"INFO en {estacion_actual.nombre_estacion}: No hay pasajeros esperando.")
            continue
        
        pasajeros_a_recoger = min(pasajeros_en_estacion, capacidad_disponible, 40)
        
        if pasajeros_a_recoger > 0:
            AsignacionFlujo.objects.create(
                id_bus=bus,
                id_ruta=ruta,
                id_estacion_origen=estacion_actual,
                pasajeros_a_recoger=pasajeros_a_recoger,
                estado_decision='Ejecutada'
            )
            log_eventos.append(f"DECISIÓN en {estacion_actual.nombre_estacion}: Recoger {pasajeros_a_recoger} pasajeros.")
            
            pasajeros_a_bordo += pasajeros_a_recoger
            bus.estado = 'En Ruta'
            bus.save()
            
            sensor = estacion_actual.sensores_set.first()
            if sensor:
                for _ in range(pasajeros_a_recoger):
                    RegistroAforo.objects.create(id_sensor=sensor, tipo_evento='Salida')
    
    log_eventos.append(f"FIN DE RUTA: Bus {bus.placa} finalizó el recorrido con {pasajeros_a_bordo} pasajeros.")
    bus.estado = 'En Estacion' 
    bus.save()

    return plan_de_ruta