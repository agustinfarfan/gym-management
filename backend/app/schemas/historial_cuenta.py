from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime

class HistorialEstadoCuentaBase(BaseModel):
    mes: int
    anio: int
    estado: str
    observaciones: Optional[str] = None

class HistorialEstadoCuentaCreate(HistorialEstadoCuentaBase):
    pass

class HistorialEstadoCuentaResponse(HistorialEstadoCuentaBase):
    id: int
    socio_id: int
    fecha_registro: datetime

    model_config = ConfigDict(from_attributes=True)
