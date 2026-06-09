from sqlalchemy.orm import Session
from app.models.admin import Administrador
from app.utils.security import verify_password, create_access_token


def authenticate_user(db: Session, email: str, password: str):
    """Verifica credenciales y retorna el usuario."""
    user = db.query(Administrador).filter(Administrador.email == email).first()
        
    if not user or not user.activo:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user


def create_token_for_user(user) -> str:
    """Genera un JWT con claims del usuario."""
    rol = getattr(user, "rol", "entrenador")  # Entrenador model doesn't have rol field, it's implicitly "entrenador"
    return create_access_token(
        data={"sub": user.email, "id": user.id, "rol": rol}
    )


def actualizar_perfil(db: Session, user, data: dict):
    from app.utils.security import hash_password
    
    for key, value in data.items():
        if value is not None:
            if key == "password":
                user.password_hash = hash_password(value)
            else:
                setattr(user, key, value)
    db.commit()
    db.refresh(user)
    return user
