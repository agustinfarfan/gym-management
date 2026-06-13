from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class HistorialEstadoCuenta(Base):
    __tablename__ = "historial_estado_cuenta"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    socio_id = Column(Integer, ForeignKey("socios.id", ondelete="CASCADE"), nullable=False)
    mes = Column(Integer, nullable=False)
    anio = Column(Integer, nullable=False)
    estado = Column(String(20), nullable=False)  # 'Pagó' o 'No pagó'
    observaciones = Column(Text, nullable=True)
    fecha_registro = Column(DateTime, server_default=func.now())

    socio = relationship("Socio", back_populates="historial_cuenta")
