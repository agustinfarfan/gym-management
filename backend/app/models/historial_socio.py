from sqlalchemy import Column, Integer, String, Date, DateTime
from sqlalchemy.sql import func
from app.database import Base


class HistorialSocio(Base):
    __tablename__ = "historial_socios"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    socio_id_original = Column(Integer, nullable=False)
    nombre = Column(String(100), nullable=False)
    apellido = Column(String(100), nullable=False)
    email = Column(String(150), nullable=False)
    dni = Column(String(15), nullable=False)
    fecha_alta_original = Column(DateTime)
    fecha_baja = Column(DateTime, server_default=func.now())
    motivo_baja = Column(String(200), nullable=True)
