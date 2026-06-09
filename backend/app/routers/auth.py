from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.schemas.auth import LoginRequest, TokenResponse, ProfileUpdate
from app.services.auth_service import authenticate_user, create_token_for_user
from app.utils.dependencies import get_db, get_current_user

router = APIRouter()


@router.post("/login", response_model=TokenResponse)
async def login(credentials: LoginRequest, db: Session = Depends(get_db)):
    """Autentica al usuario y devuelve un JWT."""
    user = authenticate_user(db, credentials.email, credentials.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = create_token_for_user(user)
    return TokenResponse(access_token=token)

@router.get("/me")
async def get_me(current_user = Depends(get_current_user)):
    """Devuelve el perfil del usuario autenticado."""
    return current_user

@router.put("/me")
async def update_me(
    data: ProfileUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Actualiza el perfil del usuario autenticado."""
    from app.services.auth_service import actualizar_perfil
    
    # Filtro por rol
    allowed_fields = ["password", "especialidades"] if current_user.rol == "entrenador" else ["nombre", "apellido", "email", "telefono", "dni", "password", "especialidades"]
    filtered_data = {k: v for k, v in data.model_dump(exclude_unset=True).items() if k in allowed_fields}
    
    updated_user = actualizar_perfil(db, current_user, filtered_data)
    return updated_user
