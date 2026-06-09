import pytest
from fastapi import HTTPException

from app.models.sucursal import Sucursal
from app.schemas.sucursal import SucursalCreate, SucursalUpdate
from app.services.sucursal_service import (
    crear_sucursal,
    obtener_sucursales,
    obtener_sucursal_por_id,
    actualizar_sucursal,
    eliminar_sucursal,
)


# ─── Helpers ────────────────────────────────────────────────────────────────

def _make_sucursal(db, nombre="Sede Central", direccion="Av. Corrientes 1234", telefono="01112345678", activo=True):
    """Inserta una sucursal directamente en la BD de prueba."""
    s = Sucursal(nombre=nombre, direccion=direccion, telefono=telefono, activo=activo)
    db.add(s)
    db.commit()
    db.refresh(s)
    return s


# ─── Tests de creación ───────────────────────────────────────────────────────

def test_crear_sucursal_exitosa(db_session):
    data = SucursalCreate(nombre="Sede Norte", direccion="Av. Libertad 500", telefono="01198765432")
    sucursal = crear_sucursal(db_session, data)

    assert sucursal.id is not None
    assert sucursal.nombre == "Sede Norte"
    assert sucursal.direccion == "Av. Libertad 500"
    assert sucursal.activo is True


def test_crear_sucursal_minima(db_session):
    """Puede crearse con solo el nombre."""
    data = SucursalCreate(nombre="Sede Sur")
    sucursal = crear_sucursal(db_session, data)

    assert sucursal.id is not None
    assert sucursal.nombre == "Sede Sur"
    assert sucursal.direccion is None
    assert sucursal.telefono is None


def test_crear_sucursal_nombre_duplicado(db_session):
    """Crear dos sucursales con el mismo nombre debe lanzar ValueError."""
    _make_sucursal(db_session, nombre="Sede Única")

    data = SucursalCreate(nombre="Sede Única")
    with pytest.raises(ValueError) as exc_info:
        crear_sucursal(db_session, data)
    assert "Ya existe una sucursal" in str(exc_info.value)


def test_crear_sucursal_nombre_vacio_falla():
    """El schema debe rechazar nombres vacíos."""
    from pydantic import ValidationError
    with pytest.raises(ValidationError):
        SucursalCreate(nombre="   ")


# ─── Tests de listado y filtros ──────────────────────────────────────────────

def test_obtener_sucursales_todas(db_session):
    _make_sucursal(db_session, nombre="Sede A")
    _make_sucursal(db_session, nombre="Sede B")
    _make_sucursal(db_session, nombre="Sede C", activo=False)

    resultado = obtener_sucursales(db_session)
    assert len(resultado) == 3


def test_filtrar_sucursales_activas(db_session):
    _make_sucursal(db_session, nombre="Activa 1", activo=True)
    _make_sucursal(db_session, nombre="Activa 2", activo=True)
    _make_sucursal(db_session, nombre="Inactiva 1", activo=False)

    activas = obtener_sucursales(db_session, activo=True)
    assert len(activas) == 2
    assert all(s.activo for s in activas)


def test_filtrar_sucursales_inactivas(db_session):
    _make_sucursal(db_session, nombre="Activa", activo=True)
    _make_sucursal(db_session, nombre="Inactiva", activo=False)

    inactivas = obtener_sucursales(db_session, activo=False)
    assert len(inactivas) == 1
    assert inactivas[0].nombre == "Inactiva"


def test_filtrar_sucursales_por_nombre(db_session):
    _make_sucursal(db_session, nombre="Sede Norte")
    _make_sucursal(db_session, nombre="Sede Sur")
    _make_sucursal(db_session, nombre="Gimnasio Central")

    resultado = obtener_sucursales(db_session, search="sede")
    assert len(resultado) == 2


def test_filtrar_sucursales_por_direccion(db_session):
    _make_sucursal(db_session, nombre="Sede A", direccion="Av. Corrientes 100")
    _make_sucursal(db_session, nombre="Sede B", direccion="Av. Santa Fe 200")

    resultado = obtener_sucursales(db_session, search="corrientes")
    assert len(resultado) == 1
    assert resultado[0].nombre == "Sede A"


# ─── Tests de obtener por ID ─────────────────────────────────────────────────

def test_obtener_sucursal_por_id_existente(db_session):
    sucursal = _make_sucursal(db_session, nombre="Sede Test")
    resultado = obtener_sucursal_por_id(db_session, sucursal.id)
    assert resultado.id == sucursal.id
    assert resultado.nombre == "Sede Test"


def test_obtener_sucursal_por_id_inexistente(db_session):
    with pytest.raises(HTTPException) as exc_info:
        obtener_sucursal_por_id(db_session, 9999)
    assert exc_info.value.status_code == 404
    assert "no encontrada" in exc_info.value.detail


# ─── Tests de actualización ──────────────────────────────────────────────────

def test_actualizar_sucursal_exitosa(db_session):
    sucursal = _make_sucursal(db_session, nombre="Sede Original", telefono="0111111111")

    data = SucursalUpdate(nombre="Sede Actualizada", telefono="0119999999")
    actualizada = actualizar_sucursal(db_session, sucursal.id, data)

    assert actualizada.nombre == "Sede Actualizada"
    assert actualizada.telefono == "0119999999"


def test_actualizar_sucursal_parcial(db_session):
    """Solo actualiza los campos enviados."""
    sucursal = _make_sucursal(db_session, nombre="Sede Parcial", direccion="Calle Vieja 1")

    data = SucursalUpdate(direccion="Calle Nueva 2")
    actualizada = actualizar_sucursal(db_session, sucursal.id, data)

    assert actualizada.nombre == "Sede Parcial"  # sin cambio
    assert actualizada.direccion == "Calle Nueva 2"


def test_actualizar_sucursal_nombre_duplicado(db_session):
    """No puede renombrarse con un nombre que ya usa otra sucursal."""
    _make_sucursal(db_session, nombre="Sede Existente")
    sucursal2 = _make_sucursal(db_session, nombre="Sede Dos")

    data = SucursalUpdate(nombre="Sede Existente")
    with pytest.raises(ValueError) as exc_info:
        actualizar_sucursal(db_session, sucursal2.id, data)
    assert "Ya existe una sucursal" in str(exc_info.value)


def test_actualizar_sucursal_mismo_nombre_ok(db_session):
    """Actualizar con el mismo nombre propio no debe fallar."""
    sucursal = _make_sucursal(db_session, nombre="Sede Misma")

    data = SucursalUpdate(nombre="Sede Misma", direccion="Nueva dirección")
    actualizada = actualizar_sucursal(db_session, sucursal.id, data)
    assert actualizada.nombre == "Sede Misma"
    assert actualizada.direccion == "Nueva dirección"


def test_actualizar_sucursal_inexistente(db_session):
    data = SucursalUpdate(nombre="Fantasma")
    with pytest.raises(HTTPException) as exc_info:
        actualizar_sucursal(db_session, 9999, data)
    assert exc_info.value.status_code == 404


# ─── Tests de baja lógica ───────────────────────────────────────────────────

def test_eliminar_sucursal_baja_logica(db_session):
    """La baja no elimina el registro, solo pone activo=False."""
    sucursal = _make_sucursal(db_session, nombre="Sede a dar de baja", activo=True)

    resultado = eliminar_sucursal(db_session, sucursal.id)

    assert resultado.activo is False
    # Sigue existiendo en la BD
    en_bd = db_session.query(Sucursal).filter(Sucursal.id == sucursal.id).first()
    assert en_bd is not None
    assert en_bd.activo is False


def test_eliminar_sucursal_inexistente(db_session):
    with pytest.raises(HTTPException) as exc_info:
        eliminar_sucursal(db_session, 9999)
    assert exc_info.value.status_code == 404
