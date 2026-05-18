from pydantic import BaseModel
from typing import Optional

class PlanBase(BaseModel):
    nombre: str
    meses: int
    precio: float
    estado: Optional[str] = "activo"

class PlanCreate(PlanBase):
    pass

class PlanUpdate(BaseModel):
    nombre: Optional[str] = None
    meses: Optional[int] = None
    precio: Optional[float] = None
    estado: Optional[str] = None

class PlanResponse(PlanBase):
    id: int

    class Config:
        from_attributes = True
