from django.urls import path
from . import api_views, views

urlpatterns = [
    # Vistas Web (Capa de Vista)
    path('', views.control_acceso, name='control_acceso'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('pagos/', views.pagos_view, name='pagos'),
    path('clases/', views.agenda_clases, name='agenda_clases'),
    path('soporte/', views.soporte_view, name='soporte'),

    # API REST v1 (Sección 7 del Informe)
    path('api/v1/socios/', api_views.api_socios, name='api_socios'),
    path('api/v1/socios/<str:dni>/', api_views.api_socio_por_dni, name='api_socio_por_dni'),
    path('api/v1/ingresos/', api_views.api_registrar_ingreso, name='api_registrar_ingreso'),
    path('api/v1/pagos/', api_views.api_pagos, name='api_pagos'),
    path('api/v1/clases/', api_views.api_clases, name='api_clases'),
    path('api/v1/clases/<int:pk>/asistencia/', api_views.api_registrar_asistencia, name='api_registrar_asistencia'),
    path('api/v1/soporte/', api_views.api_soporte, name='api_soporte'),
    path('api/v1/soporte/<int:pk>/', api_views.api_soporte_detalle, name='api_soporte_detalle'),
]
