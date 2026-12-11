from datetime import date, timedelta
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from apps.core.models import ClaseGrupal, ConsultaIncidencia, Membresia, Socio


class ActivaFitPilotoTests(TestCase):
    def setUp(self):
        self.client_api = APIClient()
        self.membresia = Membresia.objects.create(
            tipo_plan='Mensual Estándar',
            precio=120.00,
            duracion_dias=30,
        )
        self.socio = Socio.objects.create(
            codigo_socio='AF-4091',
            nombre='Carlos Mendoza Ruiz',
            dni='72845196',
            membresia=self.membresia,
            estado=Socio.ESTADO_VENCIDO,
            fecha_vencimiento=date.today() - timedelta(days=2),
        )
        self.clase = ClaseGrupal.objects.create(
            nombre_disciplina='Baile',
            entrenador='Sofía Ramírez',
            sala='Sala 1',
            horario='09:00 - 10:00',
            cupos_maximos=2,
            cupos_utilizados=1,
        )

    def test_vistas_web_responden_200(self):
        for route in ['login', 'control_acceso', 'pagos', 'agenda_clases', 'soporte']:
            resp = self.client.get(reverse(route))
            self.assertEqual(resp.status_code, 200, f'Fallo en vista {route}')

    def test_api_buscar_socio_por_dni(self):
        resp_ok = self.client_api.get('/api/v1/socios/72845196/')
        self.assertEqual(resp_ok.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_ok.json()['nombre'], 'Carlos Mendoza Ruiz')

        resp_404 = self.client_api.get('/api/v1/socios/00000000/')
        self.assertEqual(resp_404.status_code, status.HTTP_404_NOT_FOUND)

    def test_api_pago_reactiva_socio(self):
        resp = self.client_api.post(
            '/api/v1/pagos/',
            {
                'id_socio': self.socio.id,
                'id_membresia': self.membresia.id,
                'monto': '120.00',
                'metodo_pago': 'Yape / Plin',
                'fecha_pago': date.today().isoformat(),
            },
            format='json',
        )
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.socio.refresh_from_db()
        self.assertEqual(self.socio.estado, Socio.ESTADO_ACTIVO)

    def test_api_asistencia_respeta_aforo_maximo(self):
        resp_ok = self.client_api.post(f'/api/v1/clases/{self.clase.id}/asistencia/', {}, format='json')
        self.assertEqual(resp_ok.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_ok.json()['cupos_utilizados'], 2)

        resp_full = self.client_api.post(f'/api/v1/clases/{self.clase.id}/asistencia/', {}, format='json')
        self.assertEqual(resp_full.status_code, status.HTTP_400_BAD_REQUEST)

    def test_api_soporte_crea_y_resuelve_ticket(self):
        resp = self.client_api.post(
            '/api/v1/soporte/',
            {
                'tipo': ConsultaIncidencia.TIPO_TECNICA,
                'asunto': 'Falla en molinete',
                'descripcion': 'No lee código de barras',
                'area_afectada': 'Recepción',
                'prioridad': 'Alta',
            },
            format='json',
        )
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        ticket_id = resp.json()['id']

        resp_patch = self.client_api.patch(
            f'/api/v1/soporte/{ticket_id}/',
            {'estado': ConsultaIncidencia.ESTADO_RESUELTO},
            format='json',
        )
        self.assertEqual(resp_patch.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_patch.json()['estado'], ConsultaIncidencia.ESTADO_RESUELTO)
