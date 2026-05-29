from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import date, datetime
from decimal import Decimal


class PagoBase(BaseModel):
    socio_id: int
    monto: Decimal
    fecha_vencimiento: Optional[date] = None
    metodo_pago: Optional[str] = None
    observaciones: Optional[str] = None
    sucursal_id: Optional[int] = None


class PagoCreate(PagoBase):
    """Schema para POST /pagos"""
    pass


class PagoUpdate(BaseModel):
    """Schema para PUT /pagos/{id} — actualización de estado"""
    estado: Optional[str] = None
    metodo_pago: Optional[str] = None
    observaciones: Optional[str] = None


class PagoResponse(PagoBase):
    id: int
    estado: str
    fecha_pago: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
