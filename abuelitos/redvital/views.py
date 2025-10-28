from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q, Avg
from django.utils import timezone
from datetime import timedelta
from .models import*


def index(request):
    """Página de inicio"""
    membresias = Membresia.objects.filter(activa=True)
    actividades_proximas = ActividadSocial.objects.filter(
        fecha_hora__gte=timezone.now()
    ).order_by('fecha_hora')[:6]
    
    context = {
        'membresias': membresias,
        'actividades_proximas': actividades_proximas,
    }
    return render(request, 'redvital/index.html', context)


def registro(request):
    """Registro de nuevos usuarios"""
    if request.method == 'POST':
        form = RegistroUsuarioForm(request.POST, request.FILES)
        if form.is_valid():
            usuario = form.save(commit=False)
            usuario.set_password(form.cleaned_data['password'])
            usuario.tipo_usuario = 'cliente'
            usuario.save()
            login(request, usuario)
            messages.success(request, '¡Registro exitoso! Bienvenido a Red Vital.')
            return redirect('redvital:dashboard')
    else:
        form = RegistroUsuarioForm()
    
    return render(request, 'redvital/registro.html', {'form': form})


def login_view(request):
    """Inicio de sesión"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        usuario = authenticate(request, username=username, password=password)
        
        if usuario is not None:
            login(request, usuario)
            messages.success(request, f'¡Bienvenido de vuelta, {usuario.get_full_name()}!')
            return redirect('redvital:dashboard')
        else:
            messages.error(request, 'Usuario o contraseña incorrectos.')
    
    return render(request, 'redvital/login.html')


@login_required
def logout_view(request):
    """Cerrar sesión"""
    logout(request)
    messages.info(request, 'Has cerrado sesión correctamente.')
    return redirect('redvital:index')


@login_required
def dashboard(request):
    """Dashboard principal del usuario"""
    usuario = request.user
    
    # Obtener suscripción activa
    suscripcion_activa = SuscripcionMembresia.objects.filter(
        usuario=usuario,
        estado='activa'
    ).first()
    
    # Próximos servicios y citas
    proximos_servicios = ServicioAsistencial.objects.filter(
        cliente=usuario,
        fecha_servicio__gte=timezone.now(),
        estado__in=['pendiente', 'aceptado']
    ).order_by('fecha_servicio')[:5]
    
    proximas_citas = CitaMedica.objects.filter(
        cliente=usuario,
        fecha_hora__gte=timezone.now(),
        estado='programada'
    ).order_by('fecha_hora')[:5]
    
    proximas_actividades = usuario.actividades_inscritas.filter(
        fecha_hora__gte=timezone.now()
    ).order_by('fecha_hora')[:5]
    
    context = {
        'suscripcion_activa': suscripcion_activa,
        'proximos_servicios': proximos_servicios,
        'proximas_citas': proximas_citas,
        'proximas_actividades': proximas_actividades,
    }
    return render(request, 'redvital/dashboard.html', context)


@login_required
def solicitar_servicio_asistencial(request):
    """Solicitar servicio de cuidado a domicilio"""
    if request.method == 'POST':
        form = ServicioAsistencialForm(request.POST)
        if form.is_valid():
            servicio = form.save(commit=False)
            servicio.cliente = request.user
            servicio.save()
            messages.success(request, 'Servicio solicitado exitosamente. Un cuidador será asignado pronto.')
            return redirect('redvital:mis_servicios')
    else:
        form = ServicioAsistencialForm()
    
    return render(request, 'redvital/solicitar_servicio.html', {'form': form})


@login_required
def agendar_cita_medica(request):
    """Agendar cita médica"""
    if request.method == 'POST':
        form = CitaMedicaForm(request.POST)
        if form.is_valid():
            cita = form.save(commit=False)
            cita.cliente = request.user
            cita.save()
            messages.success(request, 'Cita médica agendada exitosamente.')
            return redirect('redvital:mis_citas')
    else:
        form = CitaMedicaForm()
    
    medicos_disponibles = Usuario.objects.filter(tipo_usuario='medico', verificado=True)
    
    return render(request, 'redvital/agendar_cita.html', {
        'form': form,
        'medicos': medicos_disponibles
    })


@login_required
def solicitar_transporte(request):
    """Solicitar transporte asistido"""
    if request.method == 'POST':
        form = TransporteForm(request.POST)
        if form.is_valid():
            transporte = form.save(commit=False)
            transporte.cliente = request.user
            transporte.save()
            messages.success(request, 'Transporte solicitado. Un conductor te contactará pronto.')
            return redirect('redvital:mis_transportes')
    else:
        form = TransporteForm()
    
    return render(request, 'redvital/solicitar_transporte.html', {'form': form})


@login_required
def membresias(request):
    """Ver membresías disponibles"""
    membresias_disponibles = Membresia.objects.filter(activa=True)
    
    suscripcion_actual = SuscripcionMembresia.objects.filter(
        usuario=request.user,
        estado='activa'
    ).first()
    
    context = {
        'membresias': membresias_disponibles,
        'suscripcion_actual': suscripcion_actual,
    }
    return render(request, 'redvital/membresias.html', context)


@login_required
def suscribir_membresia(request, membresia_id):
    """Suscribirse a una membresía"""
    membresia = get_object_or_404(Membresia, id=membresia_id, activa=True)
    
    # Verificar si ya tiene una suscripción activa
    suscripcion_existente = SuscripcionMembresia.objects.filter(
        usuario=request.user,
        estado='activa'
    ).first()
    
    if suscripcion_existente:
        messages.warning(request, 'Ya tienes una suscripción activa. Cancélala primero.')
        return redirect('redvital:membresias')
    
    if request.method == 'POST':
        # Crear suscripción
        fecha_vencimiento = timezone.now() + timedelta(days=30)
        suscripcion = SuscripcionMembresia.objects.create(
            usuario=request.user,
            membresia=membresia,
            fecha_vencimiento=fecha_vencimiento,
            estado='activa'
        )
        
        # Crear pago
        Pago.objects.create(
            usuario=request.user,
            tipo='membresia',
            monto_total=membresia.precio_mensual,
            suscripcion=suscripcion,
            estado='completado',
            metodo_pago='tarjeta'
        )
        
        messages.success(request, f'¡Te has suscrito exitosamente a {membresia.nombre}!')
        return redirect('redvital:dashboard')
    
    return render(request, 'redvital/confirmar_suscripcion.html', {'membresia': membresia})


@login_required
def actividades_sociales(request):
    """Ver actividades sociales disponibles"""
    # Verificar si tiene membresía Conecta+
    tiene_conecta = SuscripcionMembresia.objects.filter(
        usuario=request.user,
        membresia__tipo='conecta',
        estado='activa'
    ).exists()
    
    actividades = ActividadSocial.objects.filter(
        fecha_hora__gte=timezone.now()
    ).order_by('fecha_hora')
    
    context = {
        'actividades': actividades,
        'tiene_conecta': tiene_conecta,
    }
    return render(request, 'redvital/actividades_sociales.html', context)


@login_required
def inscribir_actividad(request, actividad_id):
    """Inscribirse a una actividad social"""
    actividad = get_object_or_404(ActividadSocial, id=actividad_id)
    
    # Verificar membresía Conecta+
    tiene_conecta = SuscripcionMembresia.objects.filter(
        usuario=request.user,
        membresia__tipo='conecta',
        estado='activa'
    ).exists()
    
    if not tiene_conecta:
        messages.error(request, 'Necesitas la Membresía Conecta+ para inscribirte.')
        return redirect('redvital:membresias')
    
    if actividad.cupos_disponibles <= 0:
        messages.error(request, 'Esta actividad ya no tiene cupos disponibles.')
        return redirect('redvital:actividades_sociales')
    
    if request.user in actividad.participantes.all():
        messages.info(request, 'Ya estás inscrito en esta actividad.')
    else:
        actividad.participantes.add(request.user)
        messages.success(request, f'¡Te has inscrito a {actividad.nombre}!')
    
    return redirect('redvital:actividades_sociales')


@login_required
def mis_servicios(request):
    """Ver servicios asistenciales solicitados"""
    servicios = ServicioAsistencial.objects.filter(
        cliente=request.user
    ).order_by('-fecha_creacion')
    
    return render(request, 'redvital/mis_servicios.html', {'servicios': servicios})


@login_required
def mis_citas(request):
    """Ver citas médicas"""
    citas = CitaMedica.objects.filter(
        cliente=request.user
    ).order_by('-fecha_creacion')
    
    return render(request, 'redvital/mis_citas.html', {'citas': citas})


@login_required
def mis_transportes(request):
    """Ver transportes solicitados"""
    transportes = Transporte.objects.filter(
        cliente=request.user
    ).order_by('-fecha_creacion')
    
    return render(request, 'redvital/mis_transportes.html', {'transportes': transportes})


@login_required
def calificar_servicio(request, tipo, id):
    """Calificar un servicio"""
    if request.method == 'POST':
        puntuacion = int(request.POST.get('puntuacion'))
        comentario = request.POST.get('comentario', '')
        
        if tipo == 'servicio':
            servicio = get_object_or_404(ServicioAsistencial, id=id, cliente=request.user)
            usuario_calificado = servicio.cuidador
            Calificacion.objects.create(
                usuario_calificador=request.user,
                usuario_calificado=usuario_calificado,
                puntuacion=puntuacion,
                comentario=comentario,
                servicio_asistencial=servicio
            )
        elif tipo == 'cita':
            cita = get_object_or_404(CitaMedica, id=id, cliente=request.user)
            usuario_calificado = cita.medico
            Calificacion.objects.create(
                usuario_calificador=request.user,
                usuario_calificado=usuario_calificado,
                puntuacion=puntuacion,
                comentario=comentario,
                cita_medica=cita
            )
        elif tipo == 'transporte':
            transporte = get_object_or_404(Transporte, id=id, cliente=request.user)
            usuario_calificado = transporte.conductor
            Calificacion.objects.create(
                usuario_calificador=request.user,
                usuario_calificado=usuario_calificado,
                puntuacion=puntuacion,
                comentario=comentario,
                transporte=transporte
            )
        
        # Actualizar calificación promedio
        promedio = Calificacion.objects.filter(
            usuario_calificado=usuario_calificado
        ).aggregate(Avg('puntuacion'))['puntuacion__avg']
        usuario_calificado.calificacion_promedio = promedio
        usuario_calificado.save()
        
        messages.success(request, '¡Gracias por tu calificación!')
        return redirect('redvital:dashboard')
    
    return redirect('redvital:dashboard')


@login_required
def mensajes(request):
    """Sistema de mensajería"""
    conversaciones = Mensaje.objects.filter(
        Q(remitente=request.user) | Q(destinatario=request.user)
    ).order_by('-fecha_envio')
    
    return render(request, 'redvital/mensajes.html', {'conversaciones': conversaciones})


@login_required
def perfil(request):
    """Perfil del usuario"""
    if request.method == 'POST':
        form = PerfilUsuarioForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Perfil actualizado correctamente.')
            return redirect('redvital:perfil')
    else:
        form = PerfilUsuarioForm(instance=request.user)
    
    return render(request, 'redvital/perfil.html', {'form': form})