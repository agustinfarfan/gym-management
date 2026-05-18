from sqlalchemy.orm import Session
from app.models.admin import Administrador
from app.utils.security import verify_password, create_access_token


def authenticate_user(db: Session, email: str, password: str) -> Administrador | None:
    """Verifica credenciales y retorna el usuario o None."""
    user = db.query(Administrador).filter(Administrador.email == email).first()
    if not user or not user.activo:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user


def create_token_for_user(user: Administrador) -> str:
    """Genera un JWT con claims del usuario."""
    return create_access_token(
        data={"sub": user.email, "id": user.id, "rol": user.rol}
    )
