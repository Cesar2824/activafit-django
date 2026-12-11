from django.db import models


class Membresia(models.Model):
    """Catálogo de planes y tarifas del gimnasio ActivaFit."""

    tipo_plan = models.CharField(max_length=100)
    precio = models.DecimalField(max_digits=8, decimal_places=2)
    duracion_dias = models.PositiveIntegerField(default=30)

    class Meta:
        verbose_name = 'Membresía'
        verbose_name_plural = 'Membresías'

    def __str__(self) -> str:
        return f"{self.tipo_plan} (S/ {self.precio})"


class Socio(models.Model):
    """Datos centralizados de los clientes/socios del gimnasio."""

    ESTADO_ACTIVO = 'Activo'
    ESTADO_VENCIDO = 'Vencido'
    ESTADOS = [
        (ESTADO_ACTIVO, 'Activo'),
        (ESTADO_VENCIDO, 'Vencido'),
    ]

    codigo_socio = models.CharField(max_length=20, blank=True)
    nombre = models.CharField(max_length=150)
    dni = models.CharField(max_length=15, unique=True)
    membresia = models.ForeignKey(Membresia, on_delete=models.PROTECT, related_name='socios')
    estado = models.CharField(max_length=20, choices=ESTADOS, default=ESTADO_ACTIVO)
    fecha_vencimiento = models.DateField()
    sede = models.CharField(max_length=120, default='Sede San Isidro - Lima')

    class Meta:
        ordering = ['nombre']

    def __str__(self) -> str:
        return f"{self.nombre} ({self.dni})"


class RegistroIngreso(models.Model):
    """Bitácora de validación de acceso en recepción/molinete."""

    socio = models.ForeignKey(Socio, on_delete=models.CASCADE, related_name='ingresos')
    molinete = models.CharField(max_length=40, default='Torniquete 1')
    estado = models.CharField(max_length=20, default='Permitido')
    fecha_hora = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-fecha_hora']

    def __str__(self) -> str:
        return f"{self.socio.nombre} - {self.estado}"


class Pago(models.Model):
    """Registro de pagos de membresías."""

    METODOS = [
        ('Efectivo', 'Efectivo'),
        ('Tarjeta POS', 'Tarjeta POS'),
        ('Yape / Plin', 'Yape / Plin'),
        ('Transf. BCP', 'Transf. BCP'),
    ]

    socio = models.ForeignKey(Socio, on_delete=models.CASCADE, related_name='pagos')
    membresia = models.ForeignKey(Membresia, on_delete=models.PROTECT)
    monto = models.DecimalField(max_digits=8, decimal_places=2)
    metodo_pago = models.CharField(max_length=30, choices=METODOS, default='Yape / Plin')
    fecha_pago = models.DateField()
    emitir_boleta = models.BooleanField(default=True)
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-fecha_pago', '-id']

    def __str__(self) -> str:
        return f"Pago #{self.id} - {self.socio.nombre} (S/ {self.monto})"


class ClaseGrupal(models.Model):
    """Horarios y control de aforo de clases grupales."""

    nombre_disciplina = models.CharField(max_length=80)
    entrenador = models.CharField(max_length=120)
    sala = models.CharField(max_length=80)
    horario = models.CharField(max_length=60)
    cupos_maximos = models.PositiveIntegerField(default=20)
    cupos_utilizados = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = 'Clase Grupal'
        verbose_name_plural = 'Clases Grupales'
        ordering = ['horario', 'nombre_disciplina']

    @property
    def porcentaje_aforo(self) -> int:
        if self.cupos_maximos == 0:
            return 0
        return min(100, round((self.cupos_utilizados / self.cupos_maximos) * 100))

    @property
    def cupos_disponibles(self) -> int:
        return max(0, self.cupos_maximos - self.cupos_utilizados)

    @property
    def nivel_aforo(self) -> str:
        pct = self.porcentaje_aforo
        if pct >= 90:
            return 'critico'
        if pct >= 70:
            return 'medio'
        return 'disponible'

    def __str__(self) -> str:
        return f"{self.nombre_disciplina} ({self.horario})"


class ConsultaIncidencia(models.Model):
    """Tickets de atención al socio e incidencias técnicas de TI."""

    TIPO_ATENCION = 'Atención al Socio'
    TIPO_TECNICA = 'Incidencia Técnica'
    TIPOS = [
        (TIPO_ATENCION, 'Atención al Socio'),
        (TIPO_TECNICA, 'Incidencia Técnica'),
    ]

    ESTADO_PENDIENTE = 'Pendiente'
    ESTADO_RESUELTO = 'Resuelto'
    ESTADOS = [
        (ESTADO_PENDIENTE, 'Pendiente'),
        (ESTADO_RESUELTO, 'Resuelto'),
    ]

    codigo = models.CharField(max_length=20, unique=True)
    tipo = models.CharField(max_length=30, choices=TIPOS, default=TIPO_ATENCION)
    socio = models.ForeignKey(Socio, null=True, blank=True, on_delete=models.SET_NULL, related_name='tickets')
    asunto = models.CharField(max_length=120)
    descripcion = models.TextField()
    area_afectada = models.CharField(max_length=60, default='Recepción')
    prioridad = models.CharField(max_length=40, default='Media')
    reportado_por = models.CharField(max_length=100, default='María Torres (Administradora)')
    estado = models.CharField(max_length=20, choices=ESTADOS, default=ESTADO_PENDIENTE)
    fecha_registro = models.DateField()

    class Meta:
        ordering = ['-id']

    def __str__(self) -> str:
        return f"{self.codigo} - {self.asunto}"
