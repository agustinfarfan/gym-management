from sqlalchemy import Column, Integer, String, Float
from app.database import Base

class Plan(Base):
    __tablename__ = "planes"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    nombre = Column(String(100), nullable=False)
    meses = Column(Integer, nullable=False, default=1)
    precio = Column(Float, nullable=False)
    estado = Column(String(20), default="activo")
