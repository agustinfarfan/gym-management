# 💪 GymManager — Sistema de Gestión de Gimnasio

Prototipo/MVP de un sistema de gestión multi-sucursal con arquitectura de tres capas, desarrollado como proyecto académico para la materia **Dirección de Proyectos Informáticos** (UADE, 2026).

---

## 🏗️ Stack Tecnológico

| Capa | Tecnología |
|------|------------|
| **Frontend** | React 19 (Vite 8), React Router 7, Axios, Tailwind CSS 3 |
| **Backend** | Python 3, FastAPI 0.136, Pydantic 2, Uvicorn |
| **Base de Datos** | SQL Server Express (SQLAlchemy 2 ORM + PyODBC) |
| **Seguridad** | JWT (JSON Web Tokens) con `python-jose` y `passlib+bcrypt` |

---

## 📁 Estructura del Proyecto

```
Prototipo/
├── backend/                  # API REST (FastAPI)
│   ├── app/
│   │   ├── main.py           # Entry point + CORS + Routers
│   │   ├── config.py         # Settings centralizados (.env)
│   │   ├── database.py       # SQLAlchemy engine + seeder inicial
│   │   ├── models/           # ORM models
│   │   │   ├── socio.py      # Socios del gimnasio
│   │   │   ├── pago.py       # Pagos / cuotas
│   │   │   ├── admin.py      # Administradores y entrenadores
│   │   │   ├── rutina.py     # Rutinas de entrenamiento
│   │   │   ├── plan.py       # Planes de membresía
│   │   │   ├── sucursal.py   # Sucursales
│   │   │   └── historial_socio.py  # Historial de cambios
│   │   ├── schemas/          # Pydantic DTOs (validación)
│   │   ├── routers/          # API endpoints
│   │   │   ├── auth.py       # Autenticación (login + JWT)
│   │   │   ├── socios.py     # CRUD socios + estado cuotas
│   │   │   ├── pagos.py      # CRUD pagos + cuotas pendientes
│   │   │   ├── admin.py      # CRUD administradores/entrenadores
│   │   │   ├── rutinas.py    # CRUD rutinas + plantillas + asignación
│   │   │   └── planes.py     # CRUD planes de membresía
│   │   ├── services/         # Lógica de negocio
│   │   └── utils/            # JWT, hashing, dependencias
│   ├── seed_admin.py         # Script de seeding manual
│   ├── requirements.txt
│   └── .env                  # Variables de entorno
├── frontend/                 # SPA (React + Vite)
│   ├── src/
│   │   ├── api/              # Axios config (interceptors + base URL)
│   │   ├── context/          # AuthContext (estado global de sesión)
│   │   ├── components/       # Layout, Sidebar, DataTable, ProtectedRoute
│   │   └── pages/            # Dashboard, Socios, Pagos, Rutinas, Entrenadores, Login
│   └── package.json
└── README.md
```

---

## 🚀 Cómo Ejecutar

### Requisitos Previos

- **Python 3.10+** instalado
- **Node.js 18+** y **npm** instalados
- **SQL Server Express** corriendo localmente (instancia `SQLEXPRESS`)
- **ODBC Driver 17 for SQL Server** instalado

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

> **Nota:** Al iniciar por primera vez, el backend crea automáticamente todas las tablas y un usuario administrador por defecto (ver sección *Credenciales por Defecto*).

### Frontend

```bash
cd frontend
npm install
npm run dev
```

El frontend corre en `http://localhost:5173` y el backend en `http://localhost:8000`.

---

## 🗄️ Configuración de Base de Datos

### Variables de Entorno (`backend/.env`)

```env
# === Database (SQL Server) ===
DB_SERVER=localhost\SQLEXPRESS
DB_NAME=gimnasio_db
DB_USER=gimnasio_user
DB_PASSWORD=GymAdmin2026!
DB_DRIVER=ODBC Driver 17 for SQL Server

# === JWT ===
SECRET_KEY=clave-secreta-cambiar-en-produccion-abc123
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

### Crear la Base de Datos y el Usuario en SQL Server

Antes de ejecutar el backend, necesitás crear la base de datos y el usuario. Abrí **SSMS** conectado como administrador (`sa` o autenticación Windows) y ejecutá:

```sql
-- 1. Crear la base de datos
CREATE DATABASE gimnasio_db;
GO

-- 2. Crear el login a nivel de servidor
CREATE LOGIN gimnasio_user WITH PASSWORD = 'GymAdmin2026!';
GO

-- 3. Usar la base de datos
USE gimnasio_db;
GO

-- 4. Crear el usuario dentro de la base de datos
CREATE USER gimnasio_user FOR LOGIN gimnasio_user;
GO

-- 5. Asignar permisos de lectura/escritura y DDL
ALTER ROLE db_owner ADD MEMBER gimnasio_user;
GO
```

### Conectarse a la Base de Datos con SSMS (SQL Server Management Studio)

1. Abrí **SQL Server Management Studio (SSMS)**.
2. En la ventana de conexión, completá los siguientes campos:

   | Campo | Valor |
   |-------|-------|
   | **Server type** | Database Engine |
   | **Server name** | `localhost\SQLEXPRESS` |
   | **Authentication** | SQL Server Authentication |
   | **Login** | `gimnasio_user` |
   | **Password** | `GymAdmin2026!` |

3. Hacé clic en **Connect**.
4. En el **Object Explorer** (panel izquierdo), desplegá:
   - `Databases` → `gimnasio_db` → `Tables`
5. Ahí vas a ver todas las tablas del sistema:

   | Tabla | Descripción |
   |-------|-------------|
   | `socios` | Datos de los socios del gimnasio |
   | `pagos` | Registro de pagos y cuotas |
   | `administradores` | Administradores y entrenadores |
   | `rutinas` | Rutinas de entrenamiento |
   | `planes` | Planes de membresía (nombre, meses, precio) |
   | `sucursales` | Sucursales del gimnasio |
   | `historial_socios` | Historial de cambios de socios |

6. Para consultar datos, hacé clic derecho en una tabla → **Select Top 1000 Rows**, o abrí una nueva query:

   ```sql
   USE gimnasio_db;
   SELECT * FROM socios;
   SELECT * FROM pagos;
   SELECT * FROM planes;
   ```

> **Tip:** También podés conectarte usando **Azure Data Studio** o desde la línea de comandos con:
> ```bash
> sqlcmd -S localhost\SQLEXPRESS -U gimnasio_user -P GymAdmin2026! -d gimnasio_db
> ```

---

## 🔐 Credenciales por Defecto

Al iniciar el backend por primera vez, se crea automáticamente un administrador:

| Campo | Valor |
|-------|-------|
| **Email** | `admin@gimnasio.com` |
| **Contraseña** | `admin123` |
| **Rol** | `admin` |

Usá estas credenciales para hacer login tanto desde el frontend (`http://localhost:5173/login`) como desde la API.

---

## 🔌 Endpoints de la API

### Autenticación

| Método | Ruta | Descripción |
|--------|------|-------------|
| `POST` | `/auth/login` | Login (devuelve JWT) |

### Socios

| Método | Ruta | Descripción |
|--------|------|-------------|
| `POST` | `/socios/` | Alta de socio |
| `GET` | `/socios/` | Listado con filtros (estado, sucursal, búsqueda) |
| `GET` | `/socios/estado-cuotas` | Estado de cuotas de todos los socios (al día / por vencer / vencido) |
| `GET` | `/socios/{id}` | Detalle de un socio |
| `PUT` | `/socios/{id}` | Actualización |
| `DELETE` | `/socios/{id}` | Baja lógica |

### Pagos

| Método | Ruta | Descripción |
|--------|------|-------------|
| `POST` | `/pagos/` | Registro de pago |
| `GET` | `/pagos/` | Listado con filtros (socio, estado, rango de fechas) |
| `GET` | `/pagos/cuotas-pendientes` | Cuotas pendientes auto-generadas |
| `GET` | `/pagos/{id}` | Detalle de un pago |
| `PUT` | `/pagos/{id}` | Actualizar pago |

### Administradores / Entrenadores

| Método | Ruta | Descripción |
|--------|------|-------------|
| `POST` | `/admin/` | Alta de administrador/entrenador (solo admin) |
| `GET` | `/admin/` | Listado con filtros (sucursal, rol) |
| `PUT` | `/admin/{id}` | Actualización (solo admin) |
| `DELETE` | `/admin/{id}` | Baja lógica (solo admin) |

### Rutinas

| Método | Ruta | Descripción |
|--------|------|-------------|
| `POST` | `/rutinas/` | Crear rutina |
| `GET` | `/rutinas/plantillas` | Obtener plantillas de rutinas |
| `GET` | `/rutinas/socio/{id}` | Rutinas asignadas a un socio |
| `PUT` | `/rutinas/{id}` | Actualizar rutina |
| `DELETE` | `/rutinas/{id}` | Eliminar rutina |
| `POST` | `/rutinas/{id}/asignar` | Asignar rutina a múltiples socios |

### Planes de Membresía

| Método | Ruta | Descripción |
|--------|------|-------------|
| `POST` | `/planes/` | Crear plan (solo admin) |
| `GET` | `/planes/` | Listar planes (filtro por estado) |
| `PUT` | `/planes/{id}` | Actualizar plan (solo admin) |
| `DELETE` | `/planes/{id}` | Eliminar plan (solo admin) |

### Health Check

| Método | Ruta | Descripción |
|--------|------|-------------|
| `GET` | `/` | Estado del servidor |

---

## 🖥️ Páginas del Frontend

| Ruta | Página | Descripción |
|------|--------|-------------|
| `/login` | Login | Inicio de sesión con email y contraseña |
| `/` | Dashboard | Panel principal con métricas y estadísticas |
| `/socios` | Socios | Gestión de socios (alta, baja, edición, búsqueda) |
| `/pagos` | Pagos | Registro y gestión de pagos, cuotas pendientes |
| `/rutinas` | Rutinas | Gestión de rutinas, plantillas y asignación |
| `/entrenadores` | Entrenadores | Gestión de entrenadores |

---

## 📖 Documentación Interactiva

Con el backend corriendo, visitá:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc
