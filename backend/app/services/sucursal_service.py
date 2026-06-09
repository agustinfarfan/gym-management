from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.sucursal import Sucursal
from app.schemas.sucursal import SucursalCreate, SucursalUpdate


def crear_sucursal(db: Session, data: SucursalCreate) -> Sucursal:
    """Crea una nueva sucursal. Valida que el nombre no esté duplicado."""
    existente = db.query(Sucursal).filter(
        Sucursal.nombre == data.nombre
    ).first()
    if existente:
        raise ValueError(f"Ya existe una sucursal con el nombre '{data.nombre}'")

    sucursal = Sucursal(**data.model_dump())
    db.add(sucursal)
    db.commit()
    db.refresh(sucursal)
    return sucursal


def obtener_sucursales(
    db: Session,
    search: str = None,
    activo: bool = None,
) -> list[Sucursal]:
    """Lista sucursales con filtros opcionales de búsqueda y estado activo."""
    query = db.query(Sucursal)

    if activo is not None:
        query = query.filter(Sucursal.activo == activo)

    if search:
        term = f"%{search.lower()}%"
        query = query.filter(
            Sucursal.nombre.ilike(term) |
            Sucursal.direccion.ilike(term)
        )

    return query.order_by(Sucursal.nombre).all()


def obtener_sucursal_por_id(db: Session, sucursal_id: int) -> Sucursal:
    """Obtiene una sucursal por su ID o lanza 404."""
    sucursal = db.query(Sucursal).filter(Sucursal.id == sucursal_id).first()
    if not sucursal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sucursal no encontrada",
        )
    return sucursal


def actualizar_sucursal(
    db: Session, sucursal_id: int, data: SucursalUpdate
) -> Sucursal:
    """Actualiza los campos de una sucursal. Valida nombre duplicado si se cambia."""
    sucursal = obtener_sucursal_por_id(db, sucursal_id)

    campos = data.model_dump(exclude_unset=True)

    # Validar nombre duplicado si se está cambiando
    if "nombre" in campos and campos["nombre"] != sucursal.nombre:
        existente = db.query(Sucursal).filter(
            Sucursal.nombre == campos["nombre"],
            Sucursal.id != sucursal_id,
        ).first()
        if existente:
            raise ValueError(f"Ya existe una sucursal con el nombre '{campos['nombre']}'")

    for key, value in campos.items():
        setattr(sucursal, key, value)

    db.commit()
    db.refresh(sucursal)
    return sucursal


def eliminar_sucursal(db: Session, sucursal_id: int) -> Sucursal:
    """Baja lógica: marca la sucursal como inactiva (activo=False)."""
    sucursal = obtener_sucursal_por_id(db, sucursal_id)
    sucursal.activo = False
    db.commit()
    db.refresh(sucursal)
    return sucursal
