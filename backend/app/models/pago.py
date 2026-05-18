from sqlalchemy import Column, Integer, String, Date, DateTime, Numeric, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Pago(Base):
    __tablename__ = "pagos"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    socio_id = Column(Integer, ForeignKey("socios.id"), nullable=False)
    monto = Column(Numeric(10, 2), nullable=False)
    fecha_pago = Column(DateTime, server_default=func.now())
    fecha_vencimiento = Column(Date)
    estado = Column(String(20), default="pendiente")  # pendiente | confirmado | rechazado
    metodo_pago = Column(String(30))  # efectivo | transferencia | tarjeta
    observaciones = Column(Text)
    sucursal_id = Column(Integer, ForeignKey("sucursales.id"), nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    socio = relationship("Socio", back_populates="pagos")
