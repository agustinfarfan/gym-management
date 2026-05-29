from app.models.admin import Administrador
from app.services.auth_service import create_token_for_user
from app.utils.security import hash_password


def test_health_check(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_login_success(client, db_session):
    # Setup
    password = "correct_password"
    hashed = hash_password(password)
    admin = Administrador(
        nombre="Admin",
        apellido="Tester",
        email="test_admin@gimnasio.com",
        password_hash=hashed,
        rol="admin",
        activo=True,
    )
    db_session.add(admin)
    db_session.commit()

    # Login request
    response = client.post(
        "/auth/login",
        json={"email": "test_admin@gimnasio.com", "password": password},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_credentials(client, db_session):
    response = client.post(
        "/auth/login",
        json={"email": "nonexistent@gimnasio.com", "password": "wrongpassword"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Email o contraseña incorrectos"


def test_get_socios_unauthorized(client):
    response = client.get("/socios")
    assert response.status_code == 401


def test_get_socios_authorized_empty(client, db_session):
    # Setup user and token
    admin = Administrador(
        nombre="Admin",
        apellido="Tester",
        email="test_admin@gimnasio.com",
        password_hash=hash_password("password"),
        rol="admin",
        activo=True,
    )
    db_session.add(admin)
    db_session.commit()
    db_session.refresh(admin)

    token = create_token_for_user(admin)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/socios", headers=headers)
    assert response.status_code == 200
    assert response.json() == []


def test_create_socio_authorized(client, db_session):
    # Setup user and token
    admin = Administrador(
        nombre="Admin",
        apellido="Tester",
        email="test_admin@gimnasio.com",
        password_hash=hash_password("password"),
        rol="admin",
        activo=True,
    )
    db_session.add(admin)
    db_session.commit()
    db_session.refresh(admin)

    token = create_token_for_user(admin)
    headers = {"Authorization": f"Bearer {token}"}

    # Create partner payload
    payload = {
        "nombre": "Esteban",
        "apellido": "Quito",
        "email": "esteban@quito.com",
        "dni": "55555555",
        "telefono": "999999",
    }

    response = client.post("/socios/", json=payload, headers=headers)
    assert response.status_code == 201
    data = response.json()
    assert data["nombre"] == "Esteban"
    assert data["email"] == "esteban@quito.com"
    assert "id" in data
