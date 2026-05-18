from sqlalchemy.orm import Session
from typing import Optional

from app.models.rutina import Rutina
from app.schemas.rutina import RutinaCreate, RutinaUpdate


def crear_rutina(db: Session, rutina_data: RutinaCreate) -> Rutina:
    rutina = Rutina(**rutina_data.model_dump())
    db.add(rutina)
    db.commit()
    db.refresh(rutina)
    return rutina


def obtener_plantillas(db: Session) -> list[Rutina]:
    return db.query(Rutina).filter(Rutina.socio_id.is_(None)).order_by(Rutina.id.desc()).all()


def obtener_rutinas_por_socio(
    db: Session, socio_id: int, estado: Optional[str] = None
) -> list[Rutina]:
    query = db.query(Rutina).filter(Rutina.socio_id == socio_id)
    if estado:
        query = query.filter(Rutina.estado == estado)
    return query.order_by(Rutina.fecha_inicio.desc()).all()


def obtener_rutina(db: Session, rutina_id: int) -> Rutina | None:
    return db.query(Rutina).filter(Rutina.id == rutina_id).first()


def actualizar_rutina(
    db: Session, rutina_id: int, data: RutinaUpdate
) -> Rutina | None:
    rutina = db.query(Rutina).filter(Rutina.id == rutina_id).first()
    if not rutina:
        return None
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(rutina, key, value)
    db.commit()
    db.commit()
    db.refresh(rutina)
    return rutina


def eliminar_rutina(db: Session, rutina_id: int) -> bool:
    rutina = db.query(Rutina).filter(Rutina.id == rutina_id).first()
    if not rutina:
        return False
    db.delete(rutina)
    db.commit()
    return True
