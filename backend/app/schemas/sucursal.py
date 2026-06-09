from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime

class SucursalBase(BaseModel):
    nombre: str
    direccion: Optional[str] = None
    telefono: Optional[str] = None
    activo: Optional[bool] = None

class SucursalResponse(SucursalBase):
    id: int
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
