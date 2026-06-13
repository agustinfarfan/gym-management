from sqlalchemy import Column, Integer, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.database import Base

class SocioClase(Base):
    __tablename__ = "socio_clase"

    socio_id = Column(Integer, ForeignKey("socios.id", ondelete="CASCADE"), primary_key=True)
    clase_id = Column(Integer, ForeignKey("clases.id", ondelete="CASCADE"), primary_key=True)
    fecha_inscripcion = Column(DateTime, server_default=func.now())
