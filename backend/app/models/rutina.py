from sqlalchemy import Column, Integer, String, Date, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Rutina(Base):
    __tablename__ = "rutinas"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    socio_id = Column(Integer, ForeignKey("socios.id"), nullable=True)
    entrenador_id = Column(Integer, ForeignKey("administradores.id"), nullable=True)
    nombre = Column(String(150), nullable=False)
    descripcion = Column(Text)
    fecha_inicio = Column(Date)
    fecha_fin = Column(Date)
    estado = Column(String(20), default="activa")  # activa | completada | cancelada
    contenido = Column(Text)  # JSON string con detalle de ejercicios
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    socio = relationship("Socio", back_populates="rutinas")
    entrenador = relationship("Administrador", back_populates="rutinas")
