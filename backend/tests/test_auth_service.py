from app.models.admin import Administrador
from app.services.auth_service import authenticate_user, create_token_for_user
from app.utils.security import hash_password, decode_access_token


def test_authenticate_user_success(db_session):
    # Setup
    password = "secretpassword"
    hashed = hash_password(password)
    admin = Administrador(
        nombre="John",
        apellido="Doe",
        email="john@example.com",
        password_hash=hashed,
        rol="admin",
        activo=True,
    )
    db_session.add(admin)
    db_session.commit()

    # Test
    authenticated = authenticate_user(db_session, "john@example.com", password)
    assert authenticated is not None
    assert authenticated.email == "john@example.com"
    assert authenticated.nombre == "John"


def test_authenticate_user_wrong_password(db_session):
    # Setup
    password = "secretpassword"
    hashed = hash_password(password)
    admin = Administrador(
        nombre="John",
        apellido="Doe",
        email="john@example.com",
        password_hash=hashed,
        rol="admin",
        activo=True,
    )
    db_session.add(admin)
    db_session.commit()

    # Test
    authenticated = authenticate_user(db_session, "john@example.com", "wrongpassword")
    assert authenticated is None


def test_authenticate_user_not_found(db_session):
    authenticated = authenticate_user(db_session, "nonexistent@example.com", "any_password")
    assert authenticated is None


def test_authenticate_user_inactive(db_session):
    # Setup
    password = "secretpassword"
    hashed = hash_password(password)
    admin = Administrador(
        nombre="John",
        apellido="Doe",
        email="john@example.com",
        password_hash=hashed,
        rol="admin",
        activo=False,  # Inactivo
    )
    db_session.add(admin)
    db_session.commit()

    # Test
    authenticated = authenticate_user(db_session, "john@example.com", password)
    assert authenticated is None


def test_create_token_for_user():
    admin = Administrador(
        id=123,
        nombre="John",
        apellido="Doe",
        email="john@example.com",
        rol="admin",
    )
    token = create_token_for_user(admin)
    assert token is not None
    assert isinstance(token, str)

    # Decode check
    payload = decode_access_token(token)
    assert payload is not None
    assert payload["sub"] == "john@example.com"
    assert payload["id"] == 123
    assert payload["rol"] == "admin"
