# Generado por Django 6.1.4 el 2026-12-11 02:31

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='ClaseGrupal',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nombre_disciplina', models.CharField(max_length=80)),
                ('entrenador', models.CharField(max_length=120)),
                ('sala', models.CharField(max_length=80)),
                ('horario', models.CharField(max_length=60)),
                ('cupos_maximos', models.PositiveIntegerField(default=20)),
                ('cupos_utilizados', models.PositiveIntegerField(default=0)),
            ],
            options={
                'verbose_name': 'Clase Grupal',
                'verbose_name_plural': 'Clases Grupales',
                'ordering': ['horario', 'nombre_disciplina'],
            },
        ),
        migrations.CreateModel(
            name='Membresia',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('tipo_plan', models.CharField(max_length=100)),
                ('precio', models.DecimalField(decimal_places=2, max_digits=8)),
                ('duracion_dias', models.PositiveIntegerField(default=30)),
            ],
            options={
                'verbose_name': 'Membresía',
                'verbose_name_plural': 'Membresías',
            },
        ),
        migrations.CreateModel(
            name='Socio',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('codigo_socio', models.CharField(blank=True, max_length=20)),
                ('nombre', models.CharField(max_length=150)),
                ('dni', models.CharField(max_length=15, unique=True)),
                ('estado', models.CharField(choices=[('Activo', 'Activo'), ('Vencido', 'Vencido')], default='Activo', max_length=20)),
                ('fecha_vencimiento', models.DateField()),
                ('sede', models.CharField(default='Sede San Isidro - Lima', max_length=120)),
                ('membresia', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='socios', to='core.membresia')),
            ],
            options={
                'ordering': ['nombre'],
            },
        ),
        migrations.CreateModel(
            name='RegistroIngreso',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('molinete', models.CharField(default='Torniquete 1', max_length=40)),
                ('estado', models.CharField(default='Permitido', max_length=20)),
                ('fecha_hora', models.DateTimeField(auto_now_add=True)),
                ('socio', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='ingresos', to='core.socio')),
            ],
            options={
                'ordering': ['-fecha_hora'],
            },
        ),
        migrations.CreateModel(
            name='Pago',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('monto', models.DecimalField(decimal_places=2, max_digits=8)),
                ('metodo_pago', models.CharField(choices=[('Efectivo', 'Efectivo'), ('Tarjeta POS', 'Tarjeta POS'), ('Yape / Plin', 'Yape / Plin'), ('Transf. BCP', 'Transf. BCP')], default='Yape / Plin', max_length=30)),
                ('fecha_pago', models.DateField()),
                ('emitir_boleta', models.BooleanField(default=True)),
                ('creado_en', models.DateTimeField(auto_now_add=True)),
                ('membresia', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='core.membresia')),
                ('socio', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='pagos', to='core.socio')),
            ],
            options={
                'ordering': ['-fecha_pago', '-id'],
            },
        ),
        migrations.CreateModel(
            name='ConsultaIncidencia',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('codigo', models.CharField(max_length=20, unique=True)),
                ('tipo', models.CharField(choices=[('Atención al Socio', 'Atención al Socio'), ('Incidencia Técnica', 'Incidencia Técnica')], default='Atención al Socio', max_length=30)),
                ('asunto', models.CharField(max_length=120)),
                ('descripcion', models.TextField()),
                ('area_afectada', models.CharField(default='Recepción', max_length=60)),
                ('prioridad', models.CharField(default='Media', max_length=40)),
                ('reportado_por', models.CharField(default='María Torres (Administradora)', max_length=100)),
                ('estado', models.CharField(choices=[('Pendiente', 'Pendiente'), ('Resuelto', 'Resuelto')], default='Pendiente', max_length=20)),
                ('fecha_registro', models.DateField()),
                ('socio', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='tickets', to='core.socio')),
            ],
            options={
                'ordering': ['-id'],
            },
        ),
    ]
