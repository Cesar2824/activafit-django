from datetime import date, timedelta
from django.core.management.base import BaseCommand
from apps.core.models import (
    ClaseGrupal,
    ConsultaIncidencia,
    Membresia,
    Pago,
    RegistroIngreso,
    Socio,
)


class Command(BaseCommand):
    help = 'Carga datos piloto iniciales para ActivaFit basados en el informe.'

    def handle(self, *args, **options):
        if Membresia.objects.exists():
            self.stdout.write(self.style.WARNING('Los datos piloto ya existen.'))
            return

        hoy = date.today()

        m_mensual = Membresia.objects.create(tipo_plan='Mensual Estándar', precio=120.00, duracion_dias=30)
        m_black = Membresia.objects.create(tipo_plan='Plan Black Anual', precio=199.00, duracion_dias=365)
        m_smart = Membresia.objects.create(tipo_plan='Plan Smart', precio=99.00, duracion_dias=30)
        m_free = Membresia.objects.create(tipo_plan='Plan Free Pass', precio=149.00, duracion_dias=30)

        s1 = Socio.objects.create(
            codigo_socio='AF-4091',
            nombre='Carlos Mendoza Ruiz',
            dni='72845196',
            membresia=m_black,
            estado=Socio.ESTADO_ACTIVO,
            fecha_vencimiento=hoy + timedelta(days=90),
            sede='Sede Miraflores - Lima (Acceso Multisede)',
        )
        s2 = Socio.objects.create(
            codigo_socio='AF-4092',
            nombre='Lucía Barrenechea',
            dni='44918230',
            membresia=m_mensual,
            estado=Socio.ESTADO_ACTIVO,
            fecha_vencimiento=hoy + timedelta(days=25),
        )
        s3 = Socio.objects.create(
            codigo_socio='AF-4093',
            nombre='Jorge Chávez Prado',
            dni='10928471',
            membresia=m_smart,
            estado=Socio.ESTADO_ACTIVO,
            fecha_vencimiento=hoy + timedelta(days=14),
        )
        s4 = Socio.objects.create(
            codigo_socio='AF-4094',
            nombre='Valeria Ramos Alva',
            dni='71829483',
            membresia=m_mensual,
            estado=Socio.ESTADO_ACTIVO,
            fecha_vencimiento=hoy + timedelta(days=18),
        )
        s5 = Socio.objects.create(
            codigo_socio='AF-4095',
            nombre='María López Vega',
            dni='87654321',
            membresia=m_mensual,
            estado=Socio.ESTADO_VENCIDO,
            fecha_vencimiento=hoy - timedelta(days=5),
        )
        s6 = Socio.objects.create(
            codigo_socio='AF-4096',
            nombre='Andrea Flores Quispe',
            dni='71203948',
            membresia=m_smart,
            estado=Socio.ESTADO_ACTIVO,
            fecha_vencimiento=hoy + timedelta(days=40),
        )
        s7 = Socio.objects.create(
            codigo_socio='AF-4097',
            nombre='Luis Ramírez Soto',
            dni='10928374',
            membresia=m_free,
            estado=Socio.ESTADO_VENCIDO,
            fecha_vencimiento=hoy - timedelta(days=2),
        )

        # Accesos recientes
        for socio, mol in [
            (s1, 'Torniquete 1'),
            (s4, 'Torniquete 1'),
            (s3, 'Torniquete 2'),
            (s2, 'Torniquete 1'),
        ]:
            RegistroIngreso.objects.create(socio=socio, molinete=mol, estado='Permitido')

        # Pagos recientes
        Pago.objects.create(socio=s1, membresia=m_black, monto=199.00, metodo_pago='Yape / Plin', fecha_pago=hoy)
        Pago.objects.create(socio=s2, membresia=m_mensual, monto=120.00, metodo_pago='Tarjeta POS', fecha_pago=hoy - timedelta(days=1))
        Pago.objects.create(socio=s6, membresia=m_smart, monto=99.00, metodo_pago='Transf. BCP', fecha_pago=hoy - timedelta(days=2))
        Pago.objects.create(socio=s4, membresia=m_mensual, monto=120.00, metodo_pago='Efectivo', fecha_pago=hoy - timedelta(days=3))

        # Clases grupales
        ClaseGrupal.objects.create(
            nombre_disciplina='Baile', entrenador='Sofía Ramírez',
            sala='Sala 1 • Principal', horario='09:00 - 10:00', cupos_maximos=20, cupos_utilizados=15,
        )
        ClaseGrupal.objects.create(
            nombre_disciplina='Funcional', entrenador='Diego Morales',
            sala='Sala 2 • Funcional', horario='10:30 - 11:30', cupos_maximos=20, cupos_utilizados=18,
        )
        ClaseGrupal.objects.create(
            nombre_disciplina='Spinning', entrenador='Andrés Castillo',
            sala='Sala 3 • Spinning Pro', horario='12:00 - 13:00', cupos_maximos=25, cupos_utilizados=12,
        )
        ClaseGrupal.objects.create(
            nombre_disciplina='Yoga', entrenador='Valeria Torres',
            sala='Sala 1 • Principal', horario='15:00 - 16:00', cupos_maximos=20, cupos_utilizados=10,
        )
        ClaseGrupal.objects.create(
            nombre_disciplina='Baile', entrenador='Sofía Ramírez',
            sala='Sala 2 • Funcional', horario='17:00 - 18:00', cupos_maximos=20, cupos_utilizados=19,
        )
        ClaseGrupal.objects.create(
            nombre_disciplina='Funcional', entrenador='Diego Morales',
            sala='Sala 3 • Spinning / Funcional', horario='18:30 - 19:30', cupos_maximos=20, cupos_utilizados=8,
        )

        # Tickets y soporte
        ConsultaIncidencia.objects.create(
            codigo='TK-001',
            tipo=ConsultaIncidencia.TIPO_ATENCION,
            socio=s1,
            asunto='Consulta sobre renovación de membresía',
            descripcion='Solicita desglose de cargos por débito recurrente no reconocidos.',
            area_afectada='Administración',
            prioridad='Media',
            estado=ConsultaIncidencia.ESTADO_PENDIENTE,
            fecha_registro=hoy,
        )
        ConsultaIncidencia.objects.create(
            codigo='TK-002',
            tipo=ConsultaIncidencia.TIPO_TECNICA,
            socio=s6,
            asunto='Error en registro de ingreso',
            descripcion='Molinete marcó código inválido por desfase horario en base local.',
            area_afectada='Recepción',
            prioridad='Alta',
            estado=ConsultaIncidencia.ESTADO_RESUELTO,
            fecha_registro=hoy - timedelta(days=1),
        )
        ConsultaIncidencia.objects.create(
            codigo='TK-003',
            tipo=ConsultaIncidencia.TIPO_ATENCION,
            socio=s7,
            asunto='Consulta sobre horarios de clases',
            descripcion='Desea confirmación de cupo en bloque de Spinning matutino 07:00.',
            area_afectada='Entrenadores',
            prioridad='Baja',
            estado=ConsultaIncidencia.ESTADO_PENDIENTE,
            fecha_registro=hoy - timedelta(days=1),
        )
        ConsultaIncidencia.objects.create(
            codigo='TK-004',
            tipo=ConsultaIncidencia.TIPO_TECNICA,
            socio=s2,
            asunto='Problema con comprobante de pago',
            descripcion='Boleta electrónica emitida sin número de RUC corporativo solicitado.',
            area_afectada='Caja / Pagos',
            prioridad='Media',
            estado=ConsultaIncidencia.ESTADO_RESUELTO,
            fecha_registro=hoy - timedelta(days=2),
        )

        self.stdout.write(self.style.SUCCESS('Datos piloto de ActivaFit cargados correctamente.'))
