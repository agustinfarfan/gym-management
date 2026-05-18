from pydantic import BaseModel, EmailStr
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
    sucursal_id: Optional[int] = None


class SocioCreate(SocioBase):
    """Schema para POST /socios"""
    pass


class SocioUpdate(BaseModel):
    """Schema para PUT /socios/{id} — todos los campos opcionales"""
    nombre: Optional[str] = None
    apellido: Optional[str] = None
    email: Optional[EmailStr] = None
    telefono: Optional[str] = None
    fecha_nacimiento: Optional[date] = None
    fecha_inicio: Optional[date] = None
    estado: Optional[str] = None
    sucursal_id: Optional[int] = None


class SocioResponse(SocioBase):
    """Schema de respuesta con campos auto-generados"""
    id: int
    estado: str
    fecha_alta: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class SocioEstadoCuotasResponse(SocioBase):
    """Schema para reporte de estado de cuotas"""
    id: int
    estado_socio: str
    estado_cuota: str
    fecha_vencimiento_actual: Optional[date] = None

    class Config:
        from_attributes = True
