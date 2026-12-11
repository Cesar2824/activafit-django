# ActivaFit — Sistema Piloto de Gestión de Membresías

Proyecto piloto desarrollado en **Python + Django + Django REST Framework** para el curso *Desarrollo de los Componentes de la Capa de Vista* (IDAT).

## Requisitos previos

- Python 3.12 o superior

## Instalación y ejecución rápida

```powershell
# 1. Crear entorno virtual
python -m venv .venv

# 2. Instalar dependencias
.\.venv\Scripts\pip.exe install -r requirements.txt

# 3. Aplicar migraciones y cargar datos piloto
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_activafit

# 4. Iniciar el servidor de desarrollo
.\.venv\Scripts\python.exe manage.py runserver
```

Abrir en el navegador: `http://127.0.0.1:8000/login/`

- **Usuario demo:** `maria.torres`
- **Contraseña demo:** `activafit2026`

## Pruebas automatizadas

```powershell
.\.venv\Scripts\python.exe manage.py test apps.core
```

## Estructura principal

- `config/`: Configuración principal de Django (`settings.py`, `urls.py`).
- `apps/core/models.py`: Modelos SQLite (`Membresia`, `Socio`, `RegistroIngreso`, `Pago`, `ClaseGrupal`, `ConsultaIncidencia`).
- `apps/core/views.py`: Vistas HTML de la Capa de Vista.
- `apps/core/api_views.py`: Endpoints REST v1 (`/api/v1/...`).
- `apps/core/templates/`: Plantillas modulares (`base.html`, `components/`, `pages/`).
- `apps/core/static/`: Hojas de estilo CSS y scripts JS.
