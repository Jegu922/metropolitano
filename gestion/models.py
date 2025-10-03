# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


class Alertas(models.Model):
    id_alerta = models.AutoField(primary_key=True)
    id_estacion = models.ForeignKey('Estaciones', models.DO_NOTHING, db_column='id_estacion', blank=True, null=True)
    timestamp_alerta = models.DateTimeField(blank=True, null=True)
    nivel_alerta = models.CharField(max_length=8)
    descripcion = models.TextField(blank=True, null=True)
    resuelta = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'Alertas'


class AsignacionFlujo(models.Model):
    id_asignacion = models.AutoField(primary_key=True)
    id_bus = models.ForeignKey('Buses', models.DO_NOTHING, db_column='id_bus', blank=True, null=True)
    id_ruta = models.ForeignKey('Rutas', models.DO_NOTHING, db_column='id_ruta', blank=True, null=True)
    id_estacion_origen = models.ForeignKey('Estaciones', models.DO_NOTHING, db_column='id_estacion_origen', blank=True, null=True)
    pasajeros_a_recoger = models.IntegerField()
    timestamp_decision = models.DateTimeField(blank=True, null=True)
    estado_decision = models.CharField(max_length=9, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'Asignacion_Flujo'


class Buses(models.Model):
    id_bus = models.AutoField(primary_key=True)
    placa = models.CharField(unique=True, max_length=10)
    capacidad_maxima_pasajeros = models.IntegerField()
    estado = models.CharField(max_length=13, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'Buses'


class DashboardOperativo(models.Model):
    id_dashboard = models.AutoField(primary_key=True)
    id_estacion = models.OneToOneField('Estaciones', models.DO_NOTHING, db_column='id_estacion', blank=True, null=True)
    aforo_actual = models.IntegerField()
    porcentaje_aforo = models.DecimalField(max_digits=5, decimal_places=2)
    nivel_congestion = models.CharField(max_length=8)
    ultima_actualizacion = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'Dashboard_Operativo'


class Estaciones(models.Model):
    id_estacion = models.AutoField(primary_key=True)
    nombre_estacion = models.CharField(max_length=100)
    capacidad_maxima = models.IntegerField()
    descripcion_ubicacion = models.CharField(max_length=255, blank=True, null=True)
    estado = models.CharField(max_length=13, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'Estaciones'


class HistorialAforo(models.Model):
    id_historial = models.AutoField(primary_key=True)
    id_estacion = models.ForeignKey(Estaciones, models.DO_NOTHING, db_column='id_estacion', blank=True, null=True)
    timestamp_registro = models.DateTimeField(blank=True, null=True)
    aforo_promedio = models.IntegerField(blank=True, null=True)
    pico_maximo_aforo = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'Historial_Aforo'


class RegistroAforo(models.Model):
    id_registro = models.AutoField(primary_key=True)
    # MODIFICA ESTA LÍNEA
    id_sensor = models.ForeignKey('Sensores', models.DO_NOTHING, db_column='id_sensor', related_name='aforos')
    timestamp_evento = models.DateTimeField()
    tipo_evento = models.CharField(max_length=7)
    conteo_pasajeros = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'Registro_Aforo'


class RegistroViajeBus(models.Model):
    id_registro_viaje = models.AutoField(primary_key=True)
    id_bus = models.ForeignKey(Buses, models.DO_NOTHING, db_column='id_bus', blank=True, null=True)
    id_ruta = models.ForeignKey('Rutas', models.DO_NOTHING, db_column='id_ruta', blank=True, null=True)
    id_estacion = models.ForeignKey(Estaciones, models.DO_NOTHING, db_column='id_estacion', blank=True, null=True)
    timestamp_llegada = models.DateTimeField(blank=True, null=True)
    timestamp_salida = models.DateTimeField(blank=True, null=True)
    pasajeros_recogidos = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'Registro_Viaje_Bus'


class Reportes(models.Model):
    id_reporte = models.AutoField(primary_key=True)
    tipo_reporte = models.CharField(max_length=100, blank=True, null=True)
    fecha_generacion = models.DateTimeField(blank=True, null=True)
    rango_fechas = models.CharField(max_length=100, blank=True, null=True)
    formato_archivo = models.CharField(max_length=10, blank=True, null=True)
    ruta_archivo = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'Reportes'


class Rutas(models.Model):
    id_ruta = models.AutoField(primary_key=True)
    nombre_ruta = models.CharField(max_length=50)
    descripcion = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'Rutas'



class Sensores(models.Model):
    id_sensor = models.AutoField(primary_key=True)
    id_estacion = models.ForeignKey(Estaciones, models.DO_NOTHING, db_column='id_estacion', blank=True, null=True)
    tipo_sensor = models.CharField(max_length=50, blank=True, null=True)
    ubicacion_puerta = models.CharField(max_length=100, blank=True, null=True)
    estado = models.CharField(max_length=13, blank=True, null=True)
    fecha_instalacion = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'Sensores'


class TramosRuta(models.Model):
    id_tramo = models.AutoField(primary_key=True)
    id_ruta = models.ForeignKey(Rutas, models.DO_NOTHING, db_column='id_ruta')
    id_estacion = models.ForeignKey(Estaciones, models.DO_NOTHING, db_column='id_estacion')
    orden_parada = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'Tramos_Ruta'

class UsuariosManager(BaseUserManager):
    def create_user(self, nombre_usuario, password=None, **extra_fields):
        if not nombre_usuario:
            raise ValueError('El nombre de usuario es obligatorio')
        user = self.model(nombre_usuario=nombre_usuario, **extra_fields)
        user.set_password(password) 
        user.save(using=self._db)
        return user

    def create_superuser(self, nombre_usuario, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)

        extra_fields.setdefault('estado', 'Activo') 

        return self.create_user(nombre_usuario, password, **extra_fields)
    
class Usuarios(AbstractBaseUser, PermissionsMixin):
    id_usuario = models.AutoField(primary_key=True)
    nombre_usuario = models.CharField(unique=True, max_length=50)
    password = models.CharField(max_length=255, db_column='contrasena_hash') 
    nombre_completo = models.CharField(max_length=150, blank=True, null=True)
    
    ESTADO_CHOICES = [
        ('Activo', 'Activo'),
        ('Inactivo', 'Inactivo'),
    ]
    estado = models.CharField(max_length=8, choices=ESTADO_CHOICES, default='Activo')
    
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    last_login = models.DateTimeField(blank=True, null=True)
    is_superuser = models.BooleanField(default=False)
    
    is_staff = models.BooleanField(default=False) 

    objects = UsuariosManager()

    USERNAME_FIELD = 'nombre_usuario'
    REQUIRED_FIELDS = []

    @property
    def is_active(self):
        "Is the user active?"
        return self.estado == 'Activo'

    class Meta:
        managed = False
        db_table = 'Usuarios'