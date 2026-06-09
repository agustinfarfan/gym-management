from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.schemas.sucursal import SucursalCreate, SucursalUpdate, SucursalResponse
from app.services.sucursal_service import (
    crear_sucursal,
    obtener_sucursales,
    obtener_sucursal_por_id,
    actualizar_sucursal,
    eliminar_sucursal,
)
from app.utils.dependencies import get_db, get_current_user, require_admin_role

router = APIRouter()


@router.post("/", response_model=SucursalResponse, status_code=status.HTTP_201_CREATED)
async def crear(
    data: SucursalCreate,
    db: Session = Depends(get_db),
    _current_user=Depends(require_admin_role),
):
    """Crea una nueva sucursal. Requiere rol administrador."""
    try:
        return crear_sucursal(db, data)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/", response_model=List[SucursalResponse])
async def listar(
    search: Optional[str] = None,
    activo: Optional[bool] = None,
    db: Session = Depends(get_db),
    _current_user=Depends(get_current_user),
):
    """Lista sucursales con filtros opcionales de búsqueda y estado."""
    return obtener_sucursales(db, search=search, activo=activo)


@router.get("/{sucursal_id}", response_model=SucursalResponse)
async def obtener(
    sucursal_id: int,
    db: Session = Depends(get_db),
    _current_user=Depends(get_current_user),
):
    """Obtiene una sucursal por ID."""
    return obtener_sucursal_por_id(db, sucursal_id)


@router.put("/{sucursal_id}", response_model=SucursalResponse)
async def actualizar(
    sucursal_id: int,
    data: SucursalUpdate,
    db: Session = Depends(get_db),
    _current_user=Depends(require_admin_role),
):
    """Actualiza los datos de una sucursal. Requiere rol administrador."""
    try:
        return actualizar_sucursal(db, sucursal_id, data)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete("/{sucursal_id}", response_model=SucursalResponse)
async def dar_de_baja(
    sucursal_id: int,
    db: Session = Depends(get_db),
    _current_user=Depends(require_admin_role),
):
    """Baja lógica de sucursal (activo=False). Requiere rol administrador."""
    return eliminar_sucursal(db, sucursal_id)
