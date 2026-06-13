from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import Optional
from datetime import date

from app.schemas.pago import PagoCreate, PagoUpdate, PagoResponse
from app.services import pago_service
from app.utils.dependencies import get_db, require_admin_role

router = APIRouter()


@router.post("/", response_model=PagoResponse, status_code=status.HTTP_201_CREATED)
async def registrar_pago(
    pago: PagoCreate,
    db: Session = Depends(get_db),
    _current_user=Depends(require_admin_role),
):
    return pago_service.crear_pago(db, pago)


@router.get("/", response_model=list[PagoResponse])
async def listar_pagos(
    socio_id: Optional[int] = Query(None),
    estado: Optional[str] = Query(None),
    metodo_pago: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    fecha_desde: Optional[date] = Query(None),
    fecha_hasta: Optional[date] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    _current_user=Depends(require_admin_role),
):
    return pago_service.obtener_pagos(
        db, socio_id, estado, metodo_pago, search, fecha_desde, fecha_hasta, skip, limit
    )


@router.get("/cuotas-pendientes")
async def cuotas_pendientes(
    db: Session = Depends(get_db),
    _current_user=Depends(require_admin_role),
):
    """
    Retorna cuotas pendientes auto-generadas para socios con deuda o pago parcial.
    Cada entrada contiene info del socio, plan, monto faltante y estado.
    """
    return pago_service.obtener_cuotas_pendientes(db)


@router.get("/{pago_id}", response_model=PagoResponse)
async def detalle_pago(
    pago_id: int,
    db: Session = Depends(get_db),
    _current_user=Depends(require_admin_role),
):
    pago = pago_service.obtener_pago(db, pago_id)
    if not pago:
        raise HTTPException(status_code=404, detail="Pago no encontrado")
    return pago


@router.put("/{pago_id}", response_model=PagoResponse)
async def actualizar_pago(
    pago_id: int,
    data: PagoUpdate,
    db: Session = Depends(get_db),
    _current_user=Depends(require_admin_role),
):
    pago = pago_service.actualizar_pago(db, pago_id, data)
    if not pago:
        raise HTTPException(status_code=404, detail="Pago no encontrado")
    return pago
