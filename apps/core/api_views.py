from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from django.db import IntegrityError
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import (
    ClaseGrupal,
    ConsultaIncidencia,
    Membresia,
    Pago,
    RegistroIngreso,
    Socio,
)


def _serializar_socio(socio: Socio) -> dict:
    ultimo = socio.ingresos.first()
    return {
        'id': socio.id,
        'codigo_socio': socio.codigo_socio or f'AF-{4000 + socio.id}',
        'nombre': socio.nombre,
        'dni': socio.dni,
        'estado': socio.estado,
        'id_membresia': socio.membresia_id,
        'tipo_plan': socio.membresia.tipo_plan,
        'precio_plan': float(socio.membresia.precio),
        'fecha_vencimiento': socio.fecha_vencimiento.strftime('%d/%m/%Y'),
        'sede': socio.sede,
        'ultimo_ingreso': (
            timezone.localtime(ultimo.fecha_hora).strftime('%d/%m/%Y - %H:%M')
            if ultimo
            else 'Sin ingresos previos'
        ),
    }


def _serializar_clase(clase: ClaseGrupal) -> dict:
    return {
        'id': clase.id,
        'nombre_disciplina': clase.nombre_disciplina,
        'entrenador': clase.entrenador,
        'sala': clase.sala,
        'horario': clase.horario,
        'cupos_maximos': clase.cupos_maximos,
        'cupos_utilizados': clase.cupos_utilizados,
        'cupos_disponibles': clase.cupos_disponibles,
        'porcentaje_aforo': clase.porcentaje_aforo,
        'nivel_aforo': clase.nivel_aforo,
    }


@api_view(['GET', 'POST'])
def api_socios(request):
    """Lista todos los socios o registra un nuevo socio (RF-01)."""
    if request.method == 'GET':
        socios = Socio.objects.select_related('membresia').all()
        return Response([_serializar_socio(s) for s in socios])

    nombre = (request.data.get('nombre') or '').strip()
    dni = (request.data.get('dni') or '').strip()
    id_membresia = request.data.get('id_membresia')

    if not nombre or not dni:
        return Response(
            {'error': 'Nombre y DNI son obligatorios.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    membresia = (
        Membresia.objects.filter(id=id_membresia).first()
        or Membresia.objects.first()
    )
    if membresia is None:
        return Response(
            {'error': 'No hay planes de membresía configurados.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        socio = Socio.objects.create(
            nombre=nombre,
            dni=dni,
            membresia=membresia,
            estado=Socio.ESTADO_ACTIVO,
            fecha_vencimiento=date.today() + timedelta(days=membresia.duracion_dias),
        )
        socio.codigo_socio = f'AF-{4090 + socio.id}'
        socio.save(update_fields=['codigo_socio'])
    except IntegrityError:
        return Response(
            {'error': f'Ya existe un socio registrado con el DNI {dni}.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    return Response(_serializar_socio(socio), status=status.HTTP_201_CREATED)


@api_view(['GET'])
def api_socio_por_dni(request, dni):
    """Busca un socio por DNI para validar su ingreso en recepción (RF-02, RNF-02)."""
    socio = Socio.objects.select_related('membresia').filter(dni=dni.strip()).first()
    if socio is None:
        return Response(
            {'error': 'Socio no registrado en el sistema.', 'dni': dni},
            status=status.HTTP_404_NOT_FOUND,
        )
    return Response(_serializar_socio(socio))


@api_view(['POST'])
def api_registrar_ingreso(request):
    """Confirma el ingreso del socio en el molinete (RF-01, RNF-03)."""
    dni = (request.data.get('dni') or '').strip()
    molinete = (request.data.get('molinete') or 'Torniquete 1').strip()
    socio = Socio.objects.filter(dni=dni).first()

    if socio is None:
        return Response(
            {'error': 'No se encontró un socio con ese DNI.'},
            status=status.HTTP_404_NOT_FOUND,
        )

    estado_acceso = 'Permitido' if socio.estado == Socio.ESTADO_ACTIVO else 'Denegado'
    ingreso = RegistroIngreso.objects.create(
        socio=socio,
        molinete=molinete,
        estado=estado_acceso,
    )
    return Response(
        {
            'id': ingreso.id,
            'hora': timezone.localtime(ingreso.fecha_hora).strftime('%H:%M'),
            'socio': socio.nombre,
            'dni': socio.dni,
            'molinete': ingreso.molinete,
            'estado': ingreso.estado,
        },
        status=status.HTTP_201_CREATED,
    )


@api_view(['GET', 'POST'])
def api_pagos(request):
    """Lista pagos registrados o procesa un nuevo pago activando la membresía (RF-03, RF-04)."""
    if request.method == 'GET':
        pagos = Pago.objects.select_related('socio', 'membresia').all()
        data = [
            {
                'id': p.id,
                'socio': p.socio.nombre,
                'dni': p.socio.dni,
                'tipo_plan': p.membresia.tipo_plan,
                'monto': float(p.monto),
                'metodo_pago': p.metodo_pago,
                'fecha_pago': p.fecha_pago.strftime('%d/%m/%Y'),
                'emitir_boleta': p.emitir_boleta,
            }
            for p in pagos
        ]
        return Response(data)

    socio_id = request.data.get('id_socio')
    membresia_id = request.data.get('id_membresia')
    metodo_pago = request.data.get('metodo_pago', 'Yape / Plin')
    emitir_boleta = bool(request.data.get('emitir_boleta', True))
    fecha_raw = request.data.get('fecha_pago')

    socio = Socio.objects.filter(id=socio_id).first()
    membresia = Membresia.objects.filter(id=membresia_id).first()

    if socio is None or membresia is None:
        return Response(
            {'error': 'Debe seleccionar un socio y un tipo de membresía válidos.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        monto = Decimal(str(request.data.get('monto') or membresia.precio))
    except InvalidOperation:
        return Response({'error': 'Monto inválido.'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        fecha_pago = date.fromisoformat(fecha_raw) if fecha_raw else date.today()
    except ValueError:
        fecha_pago = date.today()

    pago = Pago.objects.create(
        socio=socio,
        membresia=membresia,
        monto=monto,
        metodo_pago=metodo_pago,
        fecha_pago=fecha_pago,
        emitir_boleta=emitir_boleta,
    )

    # Renovar estado del socio automáticamente
    base_fecha = max(date.today(), socio.fecha_vencimiento)
    socio.membresia = membresia
    socio.estado = Socio.ESTADO_ACTIVO
    socio.fecha_vencimiento = base_fecha + timedelta(days=membresia.duracion_dias)
    socio.save()

    return Response(
        {
            'id': pago.id,
            'socio': socio.nombre,
            'dni': socio.dni,
            'tipo_plan': membresia.tipo_plan,
            'monto': float(pago.monto),
            'metodo_pago': pago.metodo_pago,
            'fecha_pago': pago.fecha_pago.strftime('%d/%m/%Y'),
            'socio_estado': socio.estado,
        },
        status=status.HTTP_201_CREATED,
    )


@api_view(['GET'])
def api_clases(request):
    """Consulta el cronograma general y cupos disponibles (RF-05, RF-07)."""
    clases = ClaseGrupal.objects.all()
    return Response([_serializar_clase(c) for c in clases])


@api_view(['POST'])
def api_registrar_asistencia(request, pk):
    """Registra la asistencia de un socio en una clase grupal (RF-09)."""
    clase = ClaseGrupal.objects.filter(id=pk).first()
    if clase is None:
        return Response({'error': 'Clase no encontrada.'}, status=status.HTTP_404_NOT_FOUND)

    if clase.cupos_utilizados >= clase.cupos_maximos:
        return Response(
            {'error': 'Aforo completo. No hay cupos disponibles en esta clase.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    clase.cupos_utilizados += 1
    clase.save(update_fields=['cupos_utilizados'])
    return Response(_serializar_clase(clase))


@api_view(['GET', 'POST'])
def api_soporte(request):
    """Lista tickets/incidencias o registra una nueva solicitud/falla (RF-10, RF-13, RF-14)."""
    if request.method == 'GET':
        tickets = ConsultaIncidencia.objects.select_related('socio').all()
        return Response(
            [
                {
                    'id': t.id,
                    'codigo': t.codigo,
                    'tipo': t.tipo,
                    'cliente': t.socio.nombre if t.socio else 'Incidencia Interna',
                    'dni': t.socio.dni if t.socio else '—',
                    'asunto': t.asunto,
                    'descripcion': t.descripcion,
                    'area_afectada': t.area_afectada,
                    'prioridad': t.prioridad,
                    'estado': t.estado,
                    'fecha_registro': t.fecha_registro.strftime('%d/%m/%Y'),
                }
                for t in tickets
            ]
        )

    asunto = (request.data.get('asunto') or '').strip()
    descripcion = (request.data.get('descripcion') or '').strip()
    if not asunto or not descripcion:
        return Response(
            {'error': 'El asunto y el detalle son obligatorios.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    socio_id = request.data.get('id_socio')
    socio = Socio.objects.filter(id=socio_id).first() if socio_id else None
    siguiente_num = (ConsultaIncidencia.objects.order_by('-id').first().id + 1) if ConsultaIncidencia.objects.exists() else 1

    ticket = ConsultaIncidencia.objects.create(
        codigo=f'TK-{siguiente_num:03d}',
        tipo=request.data.get('tipo') or ConsultaIncidencia.TIPO_TECNICA,
        socio=socio,
        asunto=asunto,
        descripcion=descripcion,
        area_afectada=request.data.get('area_afectada') or 'Recepción',
        prioridad=request.data.get('prioridad') or 'Media',
        reportado_por=request.data.get('reportado_por') or 'María Torres (Administradora)',
        estado=ConsultaIncidencia.ESTADO_PENDIENTE,
        fecha_registro=date.today(),
    )

    return Response(
        {
            'id': ticket.id,
            'codigo': ticket.codigo,
            'tipo': ticket.tipo,
            'cliente': ticket.socio.nombre if ticket.socio else 'Incidencia Interna',
            'dni': ticket.socio.dni if ticket.socio else '—',
            'asunto': ticket.asunto,
            'descripcion': ticket.descripcion,
            'area_afectada': ticket.area_afectada,
            'prioridad': ticket.prioridad,
            'estado': ticket.estado,
            'fecha_registro': ticket.fecha_registro.strftime('%d/%m/%Y'),
        },
        status=status.HTTP_201_CREATED,
    )


@api_view(['PATCH'])
def api_soporte_detalle(request, pk):
    """Actualiza el estado de un ticket o incidencia (Pendiente / Resuelto)."""
    ticket = ConsultaIncidencia.objects.filter(id=pk).first()
    if ticket is None:
        return Response({'error': 'Ticket no encontrado.'}, status=status.HTTP_404_NOT_FOUND)

    nuevo_estado = request.data.get('estado')
    if nuevo_estado in [ConsultaIncidencia.ESTADO_PENDIENTE, ConsultaIncidencia.ESTADO_RESUELTO]:
        ticket.estado = nuevo_estado
    else:
        ticket.estado = (
            ConsultaIncidencia.ESTADO_RESUELTO
            if ticket.estado == ConsultaIncidencia.ESTADO_PENDIENTE
            else ConsultaIncidencia.ESTADO_PENDIENTE
        )
    ticket.save(update_fields=['estado'])
    return Response({'id': ticket.id, 'codigo': ticket.codigo, 'estado': ticket.estado})
