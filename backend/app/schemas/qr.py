from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime


class QREdificioResponse(BaseModel):
    """Schema de respuesta con los datos del QR vigente de una sucursal."""
    id: int
    sucursal_id: Optional[int] = None
    sucursal_nombre: Optional[str] = None
    ruta_archivo: str
    nombre_original: str
    subido_por: Optional[str] = None
    fecha_subida: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class DespachoResultado(BaseModel):
    """Resultado del despacho de QR por correo."""
    total_elegibles: int
    enviados: int
    bloqueados: int
    socios_bloqueados: list[dict]
    socios_enviados: list[dict]
    errores: list[dict]
