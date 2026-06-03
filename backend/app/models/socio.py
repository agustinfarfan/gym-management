from sqlalchemy import Column, Integer, String, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Socio(Base):
    __tablename__ = "socios"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    nombre = Column(String(100), nullable=False)
    apellido = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    telefono = Column(String(20))
    dni = Column(String(15), unique=True, nullable=False)
    fecha_nacimiento = Column(Date)
    fecha_inicio = Column(Date, nullable=True)  # Added for billing start date
    fecha_alta = Column(DateTime, server_default=func.now())
    estado = Column(String(20), default="activo")  # activo | inactivo | suspendido
    estado_cuenta = Column(String(20), default="Al Día")
    plan_id = Column(Integer, ForeignKey("planes.id"), nullable=True)
    sucursal_id = Column(Integer, ForeignKey("sucursales.id"), nullable=True)
    profesor_id = Column(Integer, ForeignKey("administradores.id"), nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    plan = relationship("Plan", lazy="select")
    pagos = relationship("Pago", back_populates="socio", lazy="select", cascade="all, delete-orphan")
    rutinas = relationship("Rutina", back_populates="socio", lazy="select", cascade="all, delete-orphan")
    historial_cuenta = relationship("HistorialEstadoCuenta", back_populates="socio", lazy="select", cascade="all, delete-orphan")
    profesor = relationship("Administrador", lazy="select")
