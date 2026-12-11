from datetime import date
from django.db.models import Sum
from django.shortcuts import redirect, render

from .models import (
    ClaseGrupal,
    ConsultaIncidencia,
    Membresia,
    Pago,
    RegistroIngreso,
    Socio,
)


def _base_context(request, active_page: str) -> dict:
    """Contexto compartido para la barra superior y menú operativo lateral."""
    clases = ClaseGrupal.objects.all()
    total_max = sum(c.cupos_maximos for c in clases) or 1
    total_occ = sum(c.cupos_utilizados for c in clases)
    aforo_pct = round((total_occ / total_max) * 100)

    pendientes = ConsultaIncidencia.objects.filter(
        estado=ConsultaIncidencia.ESTADO_PENDIENTE
    ).count()

    return {
        'active_page': active_page,
        'usuario_nombre': request.session.get('usuario_nombre', 'María Torres'),
        'usuario_rol': request.session.get('usuario_rol', 'Administradora'),
        'aforo_global_pct': aforo_pct,
        'tickets_pendientes': pendientes,
    }


def login_view(request):
    """Pantalla 1: Inicio de sesión del personal (Prototipo Figma pág. 17)."""
    error = None
    if request.method == 'POST':
        usuario = (request.POST.get('usuario') or '').strip()
        password = (request.POST.get('password') or '').strip()

        if not usuario or not password:
            error = 'Ingrese su usuario y contraseña para continuar.'
        else:
            request.session['usuario_nombre'] = (
                'María Torres' if usuario.lower() in ('maria', 'maria.torres', 'admin') else usuario.title()
            )
            request.session['usuario_rol'] = 'Administradora' if 'maria' in usuario.lower() or 'admin' in usuario.lower() else 'Recepción'
            return redirect('control_acceso')

    return render(request, 'pages/login.html', {'error': error})


def logout_view(request):
    """Cierra la sesión demo y regresa a la pantalla de login."""
    request.session.flush()
    return redirect('login')


def control_acceso(request):
    """Pantalla 2: Control de Acceso / Recepción por DNI (Prototipo Figma pág. 19)."""
    ctx = _base_context(request, 'acceso')
    socio_inicial = Socio.objects.select_related('membresia').filter(dni='72845196').first() or Socio.objects.select_related('membresia').first()
    ultimos_ingresos = RegistroIngreso.objects.select_related('socio')[:6]
    membresias = Membresia.objects.all()

    ctx.update(
        {
            'socio_inicial': socio_inicial,
            'ultimos_ingresos': ultimos_ingresos,
            'membresias': membresias,
            'total_socios': Socio.objects.count(),
            'total_ingresos_hoy': RegistroIngreso.objects.count() + 214,
        }
    )
    return render(request, 'pages/control_acceso.html', ctx)


def pagos_view(request):
    """Pantalla 3: Gestión de Pagos y Cobranza (Prototipo Figma pág. 18)."""
    ctx = _base_context(request, 'pagos')
    pagos = Pago.objects.select_related('socio', 'membresia').all()
    socios = Socio.objects.select_related('membresia').all()
    membresias = Membresia.objects.all()
    total_recaudado = pagos.aggregate(total=Sum('monto'))['total'] or 0
    socios_vencidos = socios.filter(estado=Socio.ESTADO_VENCIDO).count()

    ctx.update(
        {
            'pagos': pagos,
            'socios': socios,
            'membresias': membresias,
            'total_recaudado': total_recaudado,
            'socios_vencidos': socios_vencidos,
            'fecha_hoy': date.today().isoformat(),
        }
    )
    return render(request, 'pages/pagos.html', ctx)


def agenda_clases(request):
    """Pantalla 4: Agenda y Aforo de Clases Grupales (Prototipo Figma pág. 20)."""
    ctx = _base_context(request, 'clases')
    clases = ClaseGrupal.objects.all()
    total_ocupados = sum(c.cupos_utilizados for c in clases)
    total_maximos = sum(c.cupos_maximos for c in clases) or 1
    disciplinas = sorted({c.nombre_disciplina for c in clases})

    ctx.update(
        {
            'clases': clases,
            'disciplinas': disciplinas,
            'total_ocupados': total_ocupados,
            'total_maximos': total_maximos,
            'porcentaje_global': round((total_ocupados / total_maximos) * 100),
            'fecha_hoy_texto': date.today().strftime('%d/%m/%Y'),
        }
    )
    return render(request, 'pages/agenda_clases.html', ctx)


def soporte_view(request):
    """Pantalla 5: Centro de Soporte e Incidencias (Prototipo Figma pág. 21)."""
    ctx = _base_context(request, 'soporte')
    tickets = ConsultaIncidencia.objects.select_related('socio').all()
    socios = Socio.objects.all()
    total = tickets.count() or 1
    resueltos = tickets.filter(estado=ConsultaIncidencia.ESTADO_RESUELTO).count()
    criticos = tickets.filter(prioridad='Alta', estado=ConsultaIncidencia.ESTADO_PENDIENTE).count()

    ctx.update(
        {
            'tickets': tickets,
            'socios': socios,
            'tasa_resolucion': round((resueltos / total) * 100, 1),
            'tickets_criticos': criticos,
        }
    )
    return render(request, 'pages/soporte.html', ctx)
