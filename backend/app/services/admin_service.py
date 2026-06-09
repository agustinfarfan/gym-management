from sqlalchemy.orm import Session
from typing import Optional

from app.models.admin import Administrador
from app.schemas.admin import AdminCreate, AdminUpdate
from app.utils.security import hash_password


def crear_admin(db: Session, admin_data: AdminCreate) -> Administrador:
    data = admin_data.model_dump(exclude={"password"})
    data["password_hash"] = hash_password(admin_data.password)
    admin = Administrador(**data)
    db.add(admin)
    db.commit()
    db.refresh(admin)
    return admin


def obtener_admins(
    db: Session,
    sucursal_id: Optional[int] = None,
    rol: Optional[str] = None,
    search: Optional[str] = None,
    estado: Optional[str] = None,
    especialidad: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
) -> list[Administrador]:
    query = db.query(Administrador)
    
    if estado == "activo":
        query = query.filter(Administrador.activo == True)
    elif estado == "inactivo":
        query = query.filter(Administrador.activo == False)
        
    if sucursal_id:
        query = query.filter(Administrador.sucursal_id == sucursal_id)
    if rol:
        query = query.filter(Administrador.rol == rol)
    if especialidad:
        query = query.filter(Administrador.especialidades.ilike(f"%{especialidad}%"))
    if search:
        from sqlalchemy import or_
        query = query.filter(
            or_(
                Administrador.nombre.ilike(f"{search}%"),
                Administrador.apellido.ilike(f"{search}%"),
                Administrador.dni.ilike(f"{search}%"),
                Administrador.email.ilike(f"{search}%"),
            )
        )
    return query.order_by(Administrador.id).offset(skip).limit(limit).all()


def obtener_especialidades(db: Session) -> list[str]:
    records = db.query(Administrador.especialidades).filter(Administrador.especialidades.isnot(None)).all()
    especialidades_set = set()
    for (especialidades_str,) in records:
        if especialidades_str:
            parts = [p.strip() for p in especialidades_str.split(',')]
            for p in parts:
                if p:
                    especialidades_set.add(p)
    return sorted(list(especialidades_set))


def obtener_admin(db: Session, admin_id: int) -> Administrador | None:
    return db.query(Administrador).filter(Administrador.id == admin_id).first()


def actualizar_admin(
    db: Session, admin_id: int, data: AdminUpdate
) -> Administrador | None:
    admin = db.query(Administrador).filter(Administrador.id == admin_id).first()
    if not admin:
        return None
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(admin, key, value)
    db.commit()
    db.refresh(admin)
    return admin


def baja_admin(db: Session, admin_id: int) -> Administrador | None:
    admin = db.query(Administrador).filter(Administrador.id == admin_id).first()
    if not admin:
        return None
    admin.activo = False
    db.commit()
    db.refresh(admin)
    return admin
