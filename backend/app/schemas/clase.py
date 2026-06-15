from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import datetime
from app.schemas.admin import AdminResponse


class ClaseBase(BaseModel):
    especialidad: str
    profesor_id: int
    cupo_maximo: int
    dias: Optional[str] = None
    horarios: Optional[str] = None
    sucursal_id: Optional[int] = None


class ClaseCreate(ClaseBase):
    pass


class ClaseUpdate(BaseModel):
    especialidad: Optional[str] = None
    profesor_id: Optional[int] = None
    cupo_maximo: Optional[int] = None
    dias: Optional[str] = None
    horarios: Optional[str] = None
    sucursal_id: Optional[int] = None


class ClaseResponse(ClaseBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    # Campo calculado para saber cuántos inscriptos hay
    inscriptos_count: Optional[int] = 0
    
    # Campo calculado para la sucursal
    sucursal_nombre: Optional[str] = None
    
    # Profesor titular
    profesor: Optional[AdminResponse] = None

    model_config = ConfigDict(from_attributes=True)
