from django.urls import path
from . import views

app_name = 'redvital'

urlpatterns = [
    # Páginas públicas
    path('', views.index, name='index'),
    path('registro/', views.registro, name='registro'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    path('perfil/', views.perfil, name='perfil'),
    
    # Servicios
    path('servicios/solicitar/', views.solicitar_servicio_asistencial, name='solicitar_servicio'),
    path('servicios/mis-servicios/', views.mis_servicios, name='mis_servicios'),
    
    # Citas médicas
    path('citas/agendar/', views.agendar_cita_medica, name='agendar_cita'),
    path('citas/mis-citas/', views.mis_citas, name='mis_citas'),
    
    # Transporte
    path('transporte/solicitar/', views.solicitar_transporte, name='solicitar_transporte'),
    path('transporte/mis-transportes/', views.mis_transportes, name='mis_transportes'),
    
    # Membresías
    path('membresias/', views.membresias, name='membresias'),
    path('membresias/suscribir/<int:membresia_id>/', views.suscribir_membresia, name='suscribir_membresia'),
    
    # Actividades sociales
    path('actividades/', views.actividades_sociales, name='actividades_sociales'),
    path('actividades/inscribir/<int:actividad_id>/', views.inscribir_actividad, name='inscribir_actividad'),
    
    # Calificaciones
    path('calificar/<str:tipo>/<int:id>/', views.calificar_servicio, name='calificar_servicio'),
    
    # Mensajería
    path('mensajes/', views.mensajes, name='mensajes'),
]