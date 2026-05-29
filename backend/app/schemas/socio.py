from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Optional
from datetime import date, datetime


class SocioBase(BaseModel):
    nombre: str
    apellido: str
    email: EmailStr
    telefono: Optional[str] = None
    dni: str
    fecha_nacimiento: Optional[date] = None
    fecha_inicio: Optional[date] = None
    estado: Optional[str] = "activo"
    plan_id: Optional[int] = None
    sucursal_id: Optional[int] = None


class SocioCreate(SocioBase):
    """Schema para POST /socios — incluye pago inicial opcional"""
    monto_pago_inicial: Optional[float] = None
    metodo_pago: Optional[str] = "efectivo"


class SocioUpdate(BaseModel):
    """Schema para PUT /socios/{id} — todos los campos opcionales"""
    nombre: Optional[str] = None
    apellido: Optional[str] = None
    email: Optional[EmailStr] = None
    telefono: Optional[str] = None
    fecha_nacimiento: Optional[date] = None
    fecha_inicio: Optional[date] = None
    estado: Optional[str] = None
    plan_id: Optional[int] = None
    sucursal_id: Optional[int] = None


class SocioResponse(SocioBase):
    """Schema de respuesta con campos auto-generados"""
    id: int
    estado: str
    fecha_alta: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

class SocioEstadoCuotasResponse(BaseModel):
    """Schema para reporte de estado de cuotas con info de pago parcial"""
    id: int
    nombre: str
    apellido: str
    email: str
    telefono: Optional[str] = None
    dni: str
    fecha_nacimiento: Optional[date] = None
    sucursal_id: Optional[int] = None
    estado_socio: str
    estado_cuota: str
    fecha_vencimiento_actual: Optional[date] = None
    plan_nombre: Optional[str] = None
    plan_precio: Optional[float] = None
    plan_meses: Optional[int] = None
    monto_pagado: Optional[float] = 0
    monto_faltante: Optional[float] = 0
    porcentaje_pagado: Optional[float] = 0

    model_config = ConfigDict(from_attributes=True)
