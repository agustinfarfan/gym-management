from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class QREdificio(Base):
    """
    Un QR de acceso por sucursal.
    Al subir uno nuevo para la misma sucursal, se reemplaza el anterior.
    """
    __tablename__ = "qr_edificio"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    sucursal_id = Column(Integer, ForeignKey("sucursales.id", ondelete="CASCADE"), nullable=True, index=True)
    ruta_archivo = Column(String(500), nullable=False)
    nombre_original = Column(String(255), nullable=False)
    subido_por = Column(String(150), nullable=True)
    fecha_subida = Column(DateTime, server_default=func.now(), onupdate=func.now())
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    sucursal = relationship("Sucursal", backref="qrs", foreign_keys=[sucursal_id])
