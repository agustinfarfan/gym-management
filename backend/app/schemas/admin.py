from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Optional
from datetime import datetime


class AdminBase(BaseModel):
    nombre: str
    apellido: str
    email: EmailStr
    telefono: Optional[str] = None
    dni: Optional[str] = None
    rol: Optional[str] = "entrenador"
    legajo: Optional[str] = None
    especialidades: Optional[str] = None
    activo: Optional[bool] = True
    sucursal_id: Optional[int] = None


class AdminCreate(AdminBase):
    """Incluye password en texto plano (se hashea en el service)"""
    password: str


class AdminUpdate(BaseModel):
    nombre: Optional[str] = None
    apellido: Optional[str] = None
    email: Optional[EmailStr] = None
    telefono: Optional[str] = None
    rol: Optional[str] = None
    legajo: Optional[str] = None
    especialidades: Optional[str] = None
    activo: Optional[bool] = None
    sucursal_id: Optional[int] = None


class AdminResponse(AdminBase):
    id: int
    activo: bool
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
