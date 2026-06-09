from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import date, datetime


class RutinaBase(BaseModel):
    socio_id: Optional[int] = None
    entrenador_id: Optional[int] = None
    nombre: str
    descripcion: Optional[str] = None
    fecha_inicio: Optional[date] = None
    fecha_fin: Optional[date] = None
    contenido: Optional[str] = None


class RutinaCreate(RutinaBase):
    """Schema para POST /rutinas"""
    pass


class RutinaUpdate(BaseModel):
    socio_id: Optional[int] = None
    nombre: Optional[str] = None
    descripcion: Optional[str] = None
    fecha_inicio: Optional[date] = None
    fecha_fin: Optional[date] = None
    estado: Optional[str] = None
    contenido: Optional[str] = None
    entrenador_id: Optional[int] = None


class RutinaResponse(RutinaBase):
    id: int
    estado: Optional[str] = "activa"
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

class AsignarRutinaRequest(BaseModel):
    socios_ids: list[int]
