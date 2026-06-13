from pydantic import BaseModel, EmailStr, ConfigDict, field_validator
from typing import Optional
from datetime import date, datetime
import re
from typing import List, ForwardRef, Any
from app.schemas.clase import ClaseResponse


def validate_nombre_apellido(v: str) -> str:
    v = v.strip()
    if len(v) < 2:
        raise ValueError("Debe tener al menos 2 caracteres.")
    if len(v) > 100:
        raise ValueError("Debe tener como máximo 100 caracteres.")
    if not re.match(r"^[a-zA-ZáéíóúüñÁÉÍÓÚÜÑ\s'-]+$", v):
        raise ValueError("Solo puede contener letras, espacios, guiones o apóstrofes.")
    return v


def validate_dni(v: str) -> str:
    v = v.strip()
    if not re.match(r"^\d{6,12}$", v):
        raise ValueError("DNI inválido. Debe contener entre 6 y 12 dígitos, sin puntos ni letras.")
    return v


def validate_telefono(v: str) -> str:
    v = v.strip()
    if not re.match(r"^[+\s()0-9-]{6,25}$", v):
        raise ValueError("Teléfono inválido. Debe tener entre 6 y 25 caracteres (números, espacios, guiones, paréntesis o '+').")
    return v


def validate_email(v: str) -> str:
    v = v.strip()
    if len(v) > 150:
        raise ValueError("El correo electrónico no puede superar los 150 caracteres.")
    return v


class SocioBase(BaseModel):
    nombre: str
    apellido: str
    email: EmailStr
    telefono: str
    dni: str
    fecha_nacimiento: Optional[date] = None
    fecha_inicio: Optional[date] = None
    estado: Optional[str] = None
    estado_cuenta: Optional[str] = None
    plan_id: Optional[int] = None
    sucursal_id: Optional[int] = None

    @field_validator("nombre", "apellido")
    @classmethod
    def val_nombre_apellido(cls, v: str) -> str:
        return validate_nombre_apellido(v)

    @field_validator("dni")
    @classmethod
    def val_dni(cls, v: str) -> str:
        return validate_dni(v)

    @field_validator("telefono")
    @classmethod
    def val_telefono(cls, v: str) -> str:
        return validate_telefono(v)

    @field_validator("email")
    @classmethod
    def val_email(cls, v: str) -> str:
        return validate_email(v)


class SocioCreate(SocioBase):
    """Schema para POST /socios — incluye pago inicial opcional"""
    monto_pago_inicial: Optional[float] = None
    metodo_pago: Optional[str] = None


class SocioUpdate(BaseModel):
    """Schema para PUT /socios/{id} — todos los campos opcionales"""
    nombre: Optional[str] = None
    apellido: Optional[str] = None
    email: Optional[EmailStr] = None
    telefono: Optional[str] = None
    fecha_nacimiento: Optional[date] = None
    fecha_inicio: Optional[date] = None
    estado: Optional[str] = None
    estado_cuenta: Optional[str] = None
    plan_id: Optional[int] = None
    sucursal_id: Optional[int] = None

    @field_validator("nombre", "apellido")
    @classmethod
    def val_nombre_apellido(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        return validate_nombre_apellido(v)

    @field_validator("telefono")
    @classmethod
    def val_telefono(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        return validate_telefono(v)

    @field_validator("email")
    @classmethod
    def val_email(cls, v: Optional[EmailStr]) -> Optional[EmailStr]:
        if v is None:
            return v
        return validate_email(v)



class SocioResponse(SocioBase):
    """Schema de respuesta con campos auto-generados"""
    id: int
    estado: str
    fecha_alta: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    clases: List[ClaseResponse] = []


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
