from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import Estaciones, Sensores, Usuarios, RegistroAforo, Buses, AsignacionFlujo

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id_usuario', 'nombre_usuario', 'nombre_completo', 'estado')

class RegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('nombre_usuario', 'password', 'nombre_completo')
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        user = User.objects.create_user(
            validated_data['nombre_usuario'],
            password=validated_data['password'],
            nombre_completo=validated_data.get('nombre_completo', '')
        )
        return user

class SensorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sensores
        fields = ['id_sensor', 'tipo_sensor', 'ubicacion_puerta', 'estado']

class EstacionSerializer(serializers.ModelSerializer):
    sensores = SensorSerializer(many=True, read_only=True, source='sensores_set')
    aforo_actual = serializers.IntegerField(read_only=True) 

    class Meta:
        model = Estaciones
        fields = ['id_estacion', 'nombre_estacion', 'capacidad_maxima', 'aforo_actual', 'sensores']
    
class RegistroAforoSerializer(serializers.ModelSerializer):
    nombre_estacion = serializers.CharField(source='id_sensor.id_estacion.nombre_estacion', read_only=True)
    id_sensor_str = serializers.CharField(source='id_sensor.id_sensor', read_only=True)
    
    class Meta:
        model = RegistroAforo
        fields = [
            'id_registro', 
            'timestamp_evento', 
            'tipo_evento', 
            'nombre_estacion', 
            'id_sensor_str' 
        ]

class BusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Buses
        fields = ['id_bus', 'placa', 'estado', 'capacidad_maxima_pasajeros']

class AlertaSerializer(serializers.Serializer):

    level = serializers.CharField()
    station = serializers.CharField()
    time = serializers.CharField()
    message = serializers.CharField()
    actionText = serializers.CharField()
    color = serializers.CharField()

class AsignacionFlujoSerializer(serializers.ModelSerializer):
    placa_bus = serializers.CharField(source='id_bus.placa', read_only=True)
    nombre_estacion = serializers.CharField(source='id_estacion_origen.nombre_estacion', read_only=True)

    class Meta:
        model = AsignacionFlujo
        fields = [
            'timestamp_decision',
            'placa_bus',
            'nombre_estacion',
            'pasajeros_a_recoger',
            'estado_decision'
        ]