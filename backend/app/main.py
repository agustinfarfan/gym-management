from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.config import get_settings
from app.database import init_db
from app.routers import socios, pagos, admin, rutinas, auth

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Inicializa la base de datos al arrancar el servidor."""
    init_db()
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
from app.routers import planes, sucursales
app.include_router(planes.router,  prefix="/planes",  tags=["Planes"])
app.include_router(sucursales.router, prefix="/sucursales", tags=["Sucursales"])


@app.get("/", tags=["Health"])
async def health_check():
    return {"status": "ok", "app": settings.APP_NAME, "version": "1.0.0"}
