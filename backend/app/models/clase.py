from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Clase(Base):
    __tablename__ = "clases"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    especialidad = Column(String(100), nullable=False)
    profesor_id = Column(Integer, ForeignKey("administradores.id", ondelete="SET NULL"), nullable=True)
    cupo_maximo = Column(Integer, nullable=False)
    dias = Column(String(150), nullable=True)
    horarios = Column(String(150), nullable=True)
    sucursal_id = Column(Integer, ForeignKey("sucursales.id"), nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    profesor = relationship("Administrador", back_populates="clases", lazy="select")
    socios = relationship("Socio", secondary="socio_clase", back_populates="clases", lazy="selectin")
    sucursal = relationship("Sucursal", lazy="select")
