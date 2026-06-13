# 💪 GymManager — Sistema de Gestión de Gimnasio

Prototipo/MVP de un sistema de gestión multi-sucursal con arquitectura de tres capas.

## ✨ Características Principales
- **Dashboard Personalizado:** Vistas distintas para Administradores y Entrenadores, mostrando estadísticas de pagos, alumnos y "Mis Clases Asignadas".
- **Gestión de Clases y Rutinas:** Asignación de profesores a clases, control de cupos, inscripción de socios y asignación de plantillas de rutinas.
- **Seguimiento de Cuotas:** Estado en tiempo real del progreso de pagos de los socios y notificaciones automáticas por correo.
- **Acceso por QR:** Sistema de códigos QR por sucursal con subida y previsualización.
- **Migración Masiva:** Importación directa de datos estructurados desde archivos Excel.
- **Integridad de Datos Transaccional:** Restricciones activas de bases de datos, ejecución con borrado en cascada (ON DELETE CASCADE / SET NULL) y manejo automatizado de rollbacks.

## 🏗️ Stack Tecnológico

| Capa | Tecnología |
|------|-----------|
| **Frontend** | React (Vite), React Router, Axios, Tailwind CSS |
| **Backend** | Python 3, FastAPI, Pydantic, Uvicorn |
| **Base de Datos** | SQL Server (SQLAlchemy ORM) |
| **Seguridad** | JWT (JSON Web Tokens) |

## 📁 Estructura del Proyecto

```
Prototipo/
├── backend/           # API REST (FastAPI)
│   ├── app/
│   │   ├── main.py          # Entry point
│   │   ├── config.py        # Settings (.env)
│   │   ├── database.py      # SQLAlchemy
│   │   ├── models/          # ORM models
│   │   ├── schemas/         # Pydantic DTOs
│   │   ├── routers/         # API endpoints
│   │   ├── services/        # Business logic
│   │   └── utils/           # JWT, hashing
│   ├── requirements.txt
│   └── .env
├── frontend/          # SPA (React + Vite)
│   ├── src/
│   │   ├── api/             # Axios config
│   │   ├── context/         # AuthContext
│   │   ├── components/      # Layout, Sidebar, DataTable
│   │   └── pages/           # Dashboard, Socios, Pagos, Rutinas, Entrenadores
│   └── package.json
└── README.md
```

## 🚀 Cómo Ejecutar

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

> **Nota:** Asegurate de tener SQL Server corriendo y configurar las credenciales en `backend/.env`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

El frontend corre en `http://localhost:5173` y el backend en `http://localhost:8000`.

## 🧪 Pruebas Unitarias (Testing)

### Backend (FastAPI + pytest)
Las pruebas del backend se ejecutan sobre una base de datos SQLite en memoria para garantizar aislamiento y velocidad.

1. Navega a la carpeta `backend` y activa el entorno virtual.
2. Ejecuta las pruebas con pytest:
   ```bash
   cd backend
   venv\Scripts\activate
   python -m pytest -v
   ```

### Frontend (React + Vitest)
Las pruebas del frontend utilizan Vitest y React Testing Library sobre un entorno simulado de navegador (`jsdom`).

1. Navega a la carpeta `frontend`.
2. Ejecuta las pruebas:
   ```bash
   cd frontend
   npm run test
   ```

## 🔌 Endpoints de la API

### Autenticación (`/auth`)
| Método | Ruta | Descripción |
|--------|------|-------------|
| `POST` | `/auth/login` | Login de usuario (devuelve JWT) |
| `GET`  | `/auth/me` | Obtener perfil actual |
| `PUT`  | `/auth/me` | Actualizar perfil actual |

### Socios (`/socios`)
| Método | Ruta | Descripción |
|--------|------|-------------|
| `POST` | `/socios/` | Alta de socio |
| `GET`  | `/socios/` | Listado con filtros |
| `GET`  | `/socios/estado-cuotas` | Consultar el estado de vencimiento de las cuotas |
| `GET`  | `/socios/{id}` | Detalle del socio |
| `PUT`  | `/socios/{id}` | Actualización de datos |
| `DELETE`| `/socios/{id}` | Baja de socio (Borrado en cascada) |

### Pagos (`/pagos`)
| Método | Ruta | Descripción |
|--------|------|-------------|
| `POST` | `/pagos/` | Registro de nuevo pago |
| `GET`  | `/pagos/` | Listado con filtros |
| `GET`  | `/pagos/cuotas-pendientes` | Obtener listado de cuotas por cobrar |
| `GET`  | `/pagos/{id}` | Detalle de pago |
| `PUT`  | `/pagos/{id}` | Actualizar / Confirmar pago |

### Clases (`/clases`)
| Método | Ruta | Descripción |
|--------|------|-------------|
| `POST` | `/clases/` | Crear clase |
| `GET`  | `/clases/` | Listado de clases |
| `PUT`  | `/clases/{id}` | Actualizar clase |
| `DELETE`| `/clases/{id}` | Eliminar clase |
| `GET`  | `/clases/{id}/socios` | Ver alumnos inscritos |
| `POST` | `/clases/{id}/socios/{socio_id}` | Inscribir un alumno a la clase |
| `DELETE`| `/clases/{id}/socios/{socio_id}`| Desinscribir alumno |

### Administradores / Entrenadores (`/admin`)
| Método | Ruta | Descripción |
|--------|------|-------------|
| `POST` | `/admin/` | Alta miembro del staff |
| `GET`  | `/admin/` | Listado de miembros |
| `GET`  | `/admin/especialidades` | Obtener especialidades |
| `PUT`  | `/admin/{id}` | Actualización de staff |
| `DELETE`| `/admin/{id}` | Baja de staff (Clases asumen NULL) |

### Rutinas (`/rutinas`)
| Método | Ruta | Descripción |
|--------|------|-------------|
| `POST` | `/rutinas/` | Crear rutina |
| `GET`  | `/rutinas/plantillas` | Listado de rutinas base |
| `GET`  | `/rutinas/socio/{id}` | Listar rutinas asignadas a un socio |
| `PUT`  | `/rutinas/{id}` | Actualización de rutina |
| `DELETE`| `/rutinas/{id}` | Eliminar rutina |
| `POST` | `/rutinas/{id}/asignar` | Asignar rutina a socio |

### Planes y Sucursales (`/planes` y `/sucursales`)
| Método | Ruta | Descripción |
|--------|------|-------------|
| `POST` | `/planes/` , `/sucursales/` | Alta |
| `GET`  | `/planes/` , `/sucursales/` | Listado |
| `PUT`  | `/planes/{id}` , `/sucursales/{id}`| Actualización |
| `DELETE`| `/planes/{id}`, `/sucursales/{id}`| Borrar |

### QR Edificio (`/qr`)
| Método | Ruta | Descripción |
|--------|------|-------------|
| `GET`  | `/qr/` | Listado de QRs por sucursales |
| `GET`  | `/qr/{sucursal_id}` | QR activo de una sucursal |
| `POST` | `/qr/{sucursal_id}/upload` | Subir archivo QR (multipart) |
| `POST` | `/qr/{sucursal_id}/generate`| Autogenerar código QR |
| `GET`  | `/qr/{sucursal_id}/preview` | Previsualizar imagen QR |

### Importación de Datos (`/api`)
| Método | Ruta | Descripción |
|--------|------|-------------|
| `POST` | `/api/migrar` | Procesar Excel/CSV para migración masiva |

## 📖 Documentación Interactiva

Con el backend corriendo, visitá:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

## 📦 Migración e Importación Masiva de Datos

El sistema cuenta con un módulo de importación masiva que permite la carga inicial de datos o la migración desde sistemas heredados. Un administrador puede subir un archivo Excel (`.xls`, `.xlsx`) o CSV desde la sección **Migración** del menú lateral.

El módulo analiza el archivo basándose en el nombre de la hoja o las columnas presentes y lo procesa asegurando la **transaccionalidad** (si falla una fila, se revierte todo).

### Estructura de Exportación/Importación

Para que el mapeo automático funcione correctamente, los archivos Excel deben exportarse o estructurarse siguiendo los nombres de columna especificados a continuación (sin distinción de mayúsculas/minúsculas).

#### 1. Socios
Si el archivo contiene las columnas `email` y `dni` (pero no `monto`), se procesará como Socio.
- **Obligatorias:** `nombre`, `apellido`, `email`, `dni`.
- **Opcionales:** `telefono`, `fecha_nacimiento` (DD/MM/YYYY), `fecha_inicio`, `estado` (activo, inactivo), `estado_cuenta` (Al Día, Deudor).

#### 2. Entrenadores / Administradores
Si el archivo tiene las columnas `rol` y `especialidades` o la hoja se llama "Entrenadores".
- **Obligatorias:** `nombre`, `apellido`, `email`.
- **Opcionales:** `password` (Por defecto: 123456), `dni`, `telefono`, `rol` (entrenador, admin), `legajo`, `especialidades`, `activo` (TRUE/FALSE).

#### 3. Pagos
Si la hoja contiene `monto` y `socio_dni` o se llama "Pagos".
- **Obligatorias:** `monto`, `socio_dni` (Relación: El DNI debe existir en el sistema).
- **Opcionales:** `fecha_pago`, `fecha_vencimiento`, `metodo_pago` (efectivo, transferencia, tarjeta), `estado`, `observaciones`.

#### 4. Rutinas
Si la hoja tiene `contenido` y `descripcion` o se llama "Rutinas".
- **Obligatorias:** `nombre_rutina` (o `nombre`), `socio_dni`.
- **Opcionales:** `entrenador_email` (Debe existir previamente), `descripcion`, `fecha_inicio`, `fecha_fin`, `estado`, `contenido` (JSON).
