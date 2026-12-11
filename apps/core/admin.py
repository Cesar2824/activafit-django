from django.contrib import admin
from .models import ClaseGrupal, ConsultaIncidencia, Membresia, Pago, RegistroIngreso, Socio

admin.site.register(Membresia)
admin.site.register(Socio)
admin.site.register(RegistroIngreso)
admin.site.register(Pago)
admin.site.register(ClaseGrupal)
admin.site.register(ConsultaIncidencia)
