from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from app.database import Base


class QREdificio(Base):
    """
    Tabla de un único registro que almacena el QR de acceso al edificio vigente.
    Al subir uno nuevo, se reemplaza el anterior (no hay historial).
    """
    __tablename__ = "qr_edificio"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    ruta_archivo = Column(String(500), nullable=False)   # ruta relativa en el servidor
    nombre_original = Column(String(255), nullable=False)  # nombre del archivo subido
    subido_por = Column(String(150), nullable=True)       # email del admin
    fecha_subida = Column(DateTime, server_default=func.now(), onupdate=func.now())
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
