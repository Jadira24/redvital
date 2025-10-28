from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator

class Usuario(AbstractUser):
    TIPO_USUARIO = [
        ('cliente', 'Cliente'),
        ('cuidador', 'Cuidador'),
        ('medico', 'Médico'),
        ('conductor', 'Conductor'),
        ('superusuario', 'Super Usuario'),
    ]
    
    tipo_usuario = models.CharField(max_length=20, choices=TIPO_USUARIO, default='cliente')
    telefono = models.CharField(max_length=15, blank=True)
    direccion = models.TextField(blank=True)
    fecha_nacimiento = models.DateField(null=True, blank=True)
    foto_perfil = models.ImageField(upload_to='perfiles/', null=True, blank=True)
    documento_identidad = models.CharField(max_length=20, unique=True)
    verificado = models.BooleanField(default=False)
    calificacion_promedio = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    activo = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'
    
    def __str__(self):
        return f"{self.get_full_name()} - {self.get_tipo_usuario_display()}"


class Membresia(models.Model):
    TIPO_MEMBRESIA = [
        ('esencial', 'Membresía Esencial Senior'),
        ('conecta', 'Membresía Conecta+'),
    ]
    
    nombre = models.CharField(max_length=100)
    tipo = models.CharField(max_length=20, choices=TIPO_MEMBRESIA)
    descripcion = models.TextField()
    precio_mensual = models.DecimalField(max_digits=10, decimal_places=2)
    beneficios = models.JSONField()
    activa = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = 'Membresía'
        verbose_name_plural = 'Membresías'
    
    def __str__(self):
        return f"{self.nombre} - S/{self.precio_mensual}"


class SuscripcionMembresia(models.Model):
    ESTADO = [
        ('activa', 'Activa'),
        ('cancelada', 'Cancelada'),
        ('vencida', 'Vencida'),
    ]
    
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='suscripciones')
    membresia = models.ForeignKey(Membresia, on_delete=models.CASCADE)
    fecha_inicio = models.DateTimeField(auto_now_add=True)
    fecha_vencimiento = models.DateTimeField()
    estado = models.CharField(max_length=20, choices=ESTADO, default='activa')
    renovacion_automatica = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = 'Suscripción de Membresía'
        verbose_name_plural = 'Suscripciones de Membresía'
    
    def __str__(self):
        return f"{self.usuario.get_full_name()} - {self.membresia.nombre}"


class ServicioAsistencial(models.Model):
    cliente = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='servicios_solicitados')
    cuidador = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, related_name='servicios_asignados')
    fecha_servicio = models.DateTimeField()
    duracion_horas = models.PositiveIntegerField()
    costo_hora = models.DecimalField(max_digits=10, decimal_places=2, default=30.00)
    costo_total = models.DecimalField(max_digits=10, decimal_places=2)
    descripcion = models.TextField()
    direccion_servicio = models.TextField()
    
    ESTADO = [
        ('pendiente', 'Pendiente'),
        ('aceptado', 'Aceptado'),
        ('en_curso', 'En Curso'),
        ('completado', 'Completado'),
        ('cancelado', 'Cancelado'),
    ]
    estado = models.CharField(max_length=20, choices=ESTADO, default='pendiente')
    
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Servicio Asistencial'
        verbose_name_plural = 'Servicios Asistenciales'
    
    def save(self, *args, **kwargs):
        self.costo_total = self.costo_hora * self.duracion_horas
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"Servicio {self.id} - {self.cliente.get_full_name()}"


class CitaMedica(models.Model):
    TIPO_CONSULTA = [
        ('orientacion', 'Orientación Médica'),
        ('preventiva', 'Evaluación Preventiva'),
        ('seguimiento', 'Seguimiento'),
    ]
    
    cliente = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='citas_medicas')
    medico = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, related_name='citas_asignadas')
    tipo_consulta = models.CharField(max_length=20, choices=TIPO_CONSULTA)
    fecha_hora = models.DateTimeField()
    costo = models.DecimalField(max_digits=10, decimal_places=2, default=80.00)
    motivo = models.TextField()
    notas_medicas = models.TextField(blank=True)
    
    ESTADO = [
        ('programada', 'Programada'),
        ('completada', 'Completada'),
        ('cancelada', 'Cancelada'),
    ]
    estado = models.CharField(max_length=20, choices=ESTADO, default='programada')
    
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Cita Médica'
        verbose_name_plural = 'Citas Médicas'
    
    def __str__(self):
        return f"Cita {self.id} - {self.cliente.get_full_name()} - {self.fecha_hora}"


class Transporte(models.Model):
    cliente = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='transportes_solicitados')
    conductor = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, related_name='transportes_asignados')
    fecha_hora = models.DateTimeField()
    origen = models.TextField()
    destino = models.TextField()
    distancia_km = models.DecimalField(max_digits=10, decimal_places=2)
    costo = models.DecimalField(max_digits=10, decimal_places=2)
    
    ESTADO = [
        ('solicitado', 'Solicitado'),
        ('aceptado', 'Aceptado'),
        ('en_camino', 'En Camino'),
        ('completado', 'Completado'),
        ('cancelado', 'Cancelado'),
    ]
    estado = models.CharField(max_length=20, choices=ESTADO, default='solicitado')
    
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Transporte'
        verbose_name_plural = 'Transportes'
    
    def __str__(self):
        return f"Transporte {self.id} - {self.cliente.get_full_name()}"


class ActividadSocial(models.Model):
    TIPO_ACTIVIDAD = [
        ('taller', 'Taller'),
        ('charla', 'Charla Motivacional'),
        ('juntada', 'La Juntada Vital'),
        ('virtual', 'Actividad Virtual'),
    ]
    
    nombre = models.CharField(max_length=200)
    tipo = models.CharField(max_length=20, choices=TIPO_ACTIVIDAD)
    descripcion = models.TextField()
    fecha_hora = models.DateTimeField()
    ubicacion = models.TextField()
    cupo_maximo = models.PositiveIntegerField()
    participantes = models.ManyToManyField(Usuario, related_name='actividades_inscritas', blank=True)
    es_presencial = models.BooleanField(default=True)
    link_virtual = models.URLField(blank=True)
    
    class Meta:
        verbose_name = 'Actividad Social'
        verbose_name_plural = 'Actividades Sociales'
    
    def __str__(self):
        return f"{self.nombre} - {self.fecha_hora}"
    
    @property
    def cupos_disponibles(self):
        return self.cupo_maximo - self.participantes.count()


class Calificacion(models.Model):
    usuario_calificador = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='calificaciones_dadas')
    usuario_calificado = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='calificaciones_recibidas')
    puntuacion = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comentario = models.TextField(blank=True)
    fecha = models.DateTimeField(auto_now_add=True)
    
    # Relacionar con el servicio específico
    servicio_asistencial = models.ForeignKey(ServicioAsistencial, on_delete=models.CASCADE, null=True, blank=True)
    cita_medica = models.ForeignKey(CitaMedica, on_delete=models.CASCADE, null=True, blank=True)
    transporte = models.ForeignKey(Transporte, on_delete=models.CASCADE, null=True, blank=True)
    
    class Meta:
        verbose_name = 'Calificación'
        verbose_name_plural = 'Calificaciones'
    
    def __str__(self):
        return f"Calificación de {self.usuario_calificador} a {self.usuario_calificado} - {self.puntuacion}★"


class Pago(models.Model):
    TIPO_PAGO = [
        ('membresia', 'Membresía'),
        ('servicio', 'Servicio Asistencial'),
        ('cita', 'Cita Médica'),
        ('transporte', 'Transporte'),
    ]
    
    ESTADO_PAGO = [
        ('pendiente', 'Pendiente'),
        ('completado', 'Completado'),
        ('fallido', 'Fallido'),
        ('reembolsado', 'Reembolsado'),
    ]
    
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='pagos')
    tipo = models.CharField(max_length=20, choices=TIPO_PAGO)
    monto_total = models.DecimalField(max_digits=10, decimal_places=2)
    comision_plataforma = models.DecimalField(max_digits=10, decimal_places=2)
    monto_profesional = models.DecimalField(max_digits=10, decimal_places=2)
    estado = models.CharField(max_length=20, choices=ESTADO_PAGO, default='pendiente')
    
    # Relacionar con el servicio específico
    suscripcion = models.ForeignKey(SuscripcionMembresia, on_delete=models.SET_NULL, null=True, blank=True)
    servicio_asistencial = models.ForeignKey(ServicioAsistencial, on_delete=models.SET_NULL, null=True, blank=True)
    cita_medica = models.ForeignKey(CitaMedica, on_delete=models.SET_NULL, null=True, blank=True)
    transporte = models.ForeignKey(Transporte, on_delete=models.SET_NULL, null=True, blank=True)
    
    fecha_pago = models.DateTimeField(auto_now_add=True)
    metodo_pago = models.CharField(max_length=50)
    
    class Meta:
        verbose_name = 'Pago'
        verbose_name_plural = 'Pagos'
    
    def save(self, *args, **kwargs):
        self.comision_plataforma = self.monto_total * 0.10
        self.monto_profesional = self.monto_total - self.comision_plataforma
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"Pago {self.id} - {self.usuario.get_full_name()} - S/{self.monto_total}"


class Mensaje(models.Model):
    remitente = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='mensajes_enviados')
    destinatario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='mensajes_recibidos')
    contenido = models.TextField()
    fecha_envio = models.DateTimeField(auto_now_add=True)
    leido = models.BooleanField(default=False)
    
    class Meta:
        verbose_name = 'Mensaje'
        verbose_name_plural = 'Mensajes'
        ordering = ['-fecha_envio']
    
    def __str__(self):
        return f"De {self.remitente} a {self.destinatario} - {self.fecha_envio}"


class HistorialMedico(models.Model):
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='historial_medico')
    fecha_registro = models.DateTimeField(auto_now_add=True)
    presion_arterial = models.CharField(max_length=20, blank=True)
    nivel_movilidad = models.CharField(max_length=100, blank=True)
    medicamentos = models.TextField(blank=True)
    alergias = models.TextField(blank=True)
    observaciones = models.TextField(blank=True)
    
    class Meta:
        verbose_name = 'Historial Médico'
        verbose_name_plural = 'Historiales Médicos'
        ordering = ['-fecha_registro']
    
    def __str__(self):
        return f"Historial de {self.usuario.get_full_name()} - {self.fecha_registro}"