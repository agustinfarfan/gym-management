from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import Optional

from app.schemas.admin import AdminCreate, AdminUpdate, AdminResponse
from app.services import admin_service
from app.utils.dependencies import get_db, get_current_user, require_admin_role

router = APIRouter()


@router.post("/", response_model=AdminResponse, status_code=status.HTTP_201_CREATED)
async def crear_admin(
    admin: AdminCreate,
    db: Session = Depends(get_db),
    _current_user=Depends(require_admin_role),
):
    return admin_service.crear_admin(db, admin)


@router.get("/", response_model=list[AdminResponse])
async def listar_admins(
    sucursal_id: Optional[int] = Query(None),
    rol: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    estado: Optional[str] = Query(None),
    especialidad: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    _current_user=Depends(get_current_user),
):
    return admin_service.obtener_admins(db, sucursal_id, rol, search, estado, especialidad, skip, limit)


@router.get("/especialidades", response_model=list[str])
async def listar_especialidades(
    db: Session = Depends(get_db),
    _current_user=Depends(get_current_user),
):
    return admin_service.obtener_especialidades(db)


@router.put("/{admin_id}", response_model=AdminResponse)
async def actualizar_admin(
    admin_id: int,
    data: AdminUpdate,
    db: Session = Depends(get_db),
    _current_user=Depends(require_admin_role),
):
    admin = admin_service.actualizar_admin(db, admin_id, data)
    if not admin:
        raise HTTPException(status_code=404, detail="Administrador no encontrado")
    return admin


@router.delete("/{admin_id}", response_model=AdminResponse)
async def baja_admin(
    admin_id: int,
    db: Session = Depends(get_db),
    _current_user=Depends(require_admin_role),
):
    admin = admin_service.baja_admin(db, admin_id)
    if not admin:
        raise HTTPException(status_code=404, detail="Administrador no encontrado")
    return admin
