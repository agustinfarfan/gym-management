from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import os

from app.config import get_settings
from app.database import init_db
from app.routers import socios, pagos, admin, rutinas, auth, qr, planes, sucursales, clases, dashboard
from app.tasks.scheduler import start_scheduler

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Inicializa la base de datos y el scheduler al arrancar el servidor."""
    init_db()
    start_scheduler()
    # Crear directorio de uploads si no existe
    uploads_dir = os.path.join(os.path.dirname(__file__), "..", "uploads", "qr")
    os.makedirs(uploads_dir, exist_ok=True)
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="API REST para sistema de gestión de gimnasio multi-sucursal",
    lifespan=lifespan,
)

# ── CORS ────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://localhost:5175",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
        "http://127.0.0.1:5175",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ─────────────────────────────────────────────────────────────
app.include_router(auth.router,    prefix="/auth",    tags=["Autenticación"])
app.include_router(socios.router,  prefix="/socios",  tags=["Socios"])
app.include_router(pagos.router,   prefix="/pagos",   tags=["Pagos"])
app.include_router(admin.router,   prefix="/admin",   tags=["Administradores / Entrenadores"])
app.include_router(rutinas.router, prefix="/rutinas", tags=["Rutinas"])
app.include_router(qr.router,      prefix="/qr",      tags=["QR Edificio"])
from app.routers import planes, sucursales, importacion
app.include_router(planes.router,  prefix="/planes",  tags=["Planes"])
app.include_router(sucursales.router, prefix="/sucursales", tags=["Sucursales"])
app.include_router(clases.router, prefix="/clases", tags=["Clases"])
app.include_router(importacion.router, prefix="/api", tags=["Importación"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["Dashboard"])

# Montar carpeta uploads como archivos estáticos
uploads_path = os.path.join(os.path.dirname(__file__), "..", "uploads")
os.makedirs(uploads_path, exist_ok=True)
app.mount("/static", StaticFiles(directory=uploads_path), name="static")


@app.get("/", tags=["Health"])
async def health_check():
    return {"status": "ok", "app": settings.APP_NAME, "version": "1.0.0"}
