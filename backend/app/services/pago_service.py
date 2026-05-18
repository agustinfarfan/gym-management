from sqlalchemy.orm import Session
from typing import Optional
from datetime import date

from app.models.pago import Pago
from app.schemas.pago import PagoCreate, PagoUpdate


def crear_pago(db: Session, pago_data: PagoCreate) -> Pago:
    pago = Pago(**pago_data.model_dump())
    db.add(pago)
    db.commit()
    db.refresh(pago)
    return pago


def obtener_pagos(
    db: Session,
    socio_id: Optional[int] = None,
    estado: Optional[str] = None,
    fecha_desde: Optional[date] = None,
    fecha_hasta: Optional[date] = None,
    skip: int = 0,
    limit: int = 100,
) -> list[Pago]:
    query = db.query(Pago)
    if socio_id:
        query = query.filter(Pago.socio_id == socio_id)
    if estado:
        query = query.filter(Pago.estado == estado)
    if fecha_desde:
        query = query.filter(Pago.fecha_pago >= fecha_desde)
    if fecha_hasta:
        query = query.filter(Pago.fecha_pago <= fecha_hasta)
    return query.order_by(Pago.fecha_pago.desc()).offset(skip).limit(limit).all()


def obtener_pago(db: Session, pago_id: int) -> Pago | None:
    return db.query(Pago).filter(Pago.id == pago_id).first()


def actualizar_pago(db: Session, pago_id: int, data: PagoUpdate) -> Pago | None:
    pago = db.query(Pago).filter(Pago.id == pago_id).first()
    if not pago:
        return None
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(pago, key, value)
    db.commit()
    db.refresh(pago)
    return pago
