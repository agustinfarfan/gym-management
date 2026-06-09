from datetime import date, timedelta
import pytest
from pydantic import ValidationError
from app.models.plan import Plan
from app.models.socio import Socio
from app.models.pago import Pago
from app.models.historial_socio import HistorialSocio
from app.schemas.socio import SocioCreate, SocioUpdate
from app.services.socio_service import (
    crear_socio,
    obtener_socios,
    actualizar_socio,
    baja_socio,
    obtener_estado_cuotas,
)


def test_crear_socio_pago_completo(db_session):
    # Setup: plan
    plan = Plan(nombre="Mensual", meses=1, precio=1000.0, estado="activo")
    db_session.add(plan)
    db_session.commit()

    # Data
    socio_data = SocioCreate(
        nombre="Juan",
        apellido="Perez",
        email="juan@perez.com",
        dni="12345678",
        telefono="12345678",
        fecha_inicio=date.today(),
        plan_id=plan.id,
        monto_pago_inicial=1000.0,
        metodo_pago="efectivo",
    )

    # Execution
    socio = crear_socio(db_session, socio_data)

    # Verification
    assert socio.id is not None
    assert socio.nombre == "Juan"
    assert socio.plan_id == plan.id

    # Check Pago was created
    pagos = db_session.query(Pago).filter(Pago.socio_id == socio.id).all()
    assert len(pagos) == 1
    assert pagos[0].monto == 1000.0
    assert pagos[0].estado == "confirmado"
    assert pagos[0].fecha_vencimiento > date.today()


def test_crear_socio_pago_parcial(db_session):
    plan = Plan(nombre="Mensual", meses=1, precio=1000.0, estado="activo")
    db_session.add(plan)
    db_session.commit()

    socio_data = SocioCreate(
        nombre="Juan",
        apellido="Perez",
        email="juan@perez.com",
        dni="12345678",
        telefono="12345678",
        fecha_inicio=date.today(),
        plan_id=plan.id,
        monto_pago_inicial=400.0,
        metodo_pago="tarjeta",
    )

    socio = crear_socio(db_session, socio_data)
    pagos = db_session.query(Pago).filter(Pago.socio_id == socio.id).all()
    assert len(pagos) == 1
    assert pagos[0].monto == 400.0
    assert pagos[0].estado == "parcial"
    assert "Faltante: $600" in pagos[0].observaciones


def test_crear_socio_sin_pago(db_session):
    plan = Plan(nombre="Mensual", meses=1, precio=1000.0, estado="activo")
    db_session.add(plan)
    db_session.commit()

    socio_data = SocioCreate(
        nombre="Juan",
        apellido="Perez",
        email="juan@perez.com",
        dni="12345678",
        telefono="12345678",
        fecha_inicio=date.today(),
        plan_id=plan.id,
        monto_pago_inicial=0.0,
    )

    socio = crear_socio(db_session, socio_data)
    pagos = db_session.query(Pago).filter(Pago.socio_id == socio.id).all()
    assert len(pagos) == 1
    assert pagos[0].monto == 0.0
    assert pagos[0].estado == "parcial"
    assert "Deuda total: $1000" in pagos[0].observaciones


def test_obtener_socios_y_filtros(db_session):
    s1 = Socio(nombre="Alicia", apellido="Smith", email="alice@smith.com", dni="111111", telefono="12345678", estado="activo")
    s2 = Socio(nombre="Bob", apellido="Jones", email="bob@jones.com", dni="222222", telefono="12345678", estado="inactivo")
    db_session.add_all([s1, s2])
    db_session.commit()

    # Test all
    todos = obtener_socios(db_session)
    assert len(todos) == 2

    # Test search
    filtrados_search = obtener_socios(db_session, search="smith")
    assert len(filtrados_search) == 1
    assert filtrados_search[0].nombre == "Alicia"

    # Test state
    filtrados_estado = obtener_socios(db_session, estado="inactivo")
    assert len(filtrados_estado) == 1
    assert filtrados_estado[0].nombre == "Bob"


def test_actualizar_socio(db_session):
    socio = Socio(nombre="Pedro", apellido="Pica", email="pedro@pica.com", dni="999999", telefono="12345678", estado="activo")
    db_session.add(socio)
    db_session.commit()

    update_data = SocioUpdate(nombre="Pedro Pablo", telefono="123456")
    updated = actualizar_socio(db_session, socio.id, update_data)
    assert updated is not None
    assert updated.nombre == "Pedro Pablo"
    assert updated.telefono == "123456"


def test_baja_socio(db_session):
    socio = Socio(nombre="Pedro", apellido="Pica", email="pedro@pica.com", dni="999999", telefono="12345678", estado="activo")
    db_session.add(socio)
    db_session.commit()

    # Delete
    deleted = baja_socio(db_session, socio.id)
    assert deleted is not None

    # Check database: socio deleted
    assert db_session.query(Socio).filter(Socio.id == socio.id).first() is None

    # Check HistorialSocio created
    historial = db_session.query(HistorialSocio).filter(HistorialSocio.socio_id_original == socio.id).first()
    assert historial is not None
    assert historial.nombre == "Pedro"
    assert historial.apellido == "Pica"


def test_obtener_estado_cuotas_vencido_y_al_dia(db_session):
    # Setup plan
    plan = Plan(nombre="Mensual", meses=1, precio=1000.0, estado="activo")
    db_session.add(plan)
    db_session.flush()

    # Socio 1: Al día (paid fully, expiration in the future)
    s1 = Socio(nombre="Juan", apellido="AlDia", email="aldia@test.com", dni="1234567", telefono="12345678", plan_id=plan.id, estado="activo")
    # Socio 2: Vencido (paid fully but expired)
    s2 = Socio(nombre="Pedro", apellido="Vencido", email="vencido@test.com", dni="4567890", telefono="12345678", plan_id=plan.id, estado="activo")
    # Socio 3: Por vencer (expiration is 3 days from now)
    s3 = Socio(nombre="Maria", apellido="PorVencer", email="porvencer@test.com", dni="7890123", telefono="12345678", plan_id=plan.id, estado="activo")

    db_session.add_all([s1, s2, s3])
    db_session.flush()

    hoy = date.today()

    p1 = Pago(socio_id=s1.id, monto=1000.0, fecha_vencimiento=hoy + timedelta(days=15), estado="confirmado")
    p2 = Pago(socio_id=s2.id, monto=1000.0, fecha_vencimiento=hoy - timedelta(days=2), estado="confirmado")
    p3 = Pago(socio_id=s3.id, monto=1000.0, fecha_vencimiento=hoy + timedelta(days=3), estado="confirmado")

    db_session.add_all([p1, p2, p3])
    db_session.commit()

    # Run logic
    estados = obtener_estado_cuotas(db_session)
    assert len(estados) == 3

    estados_dict = {est["id"]: est["estado_cuota"] for est in estados}
    assert estados_dict[s1.id] == "al_dia"
    assert estados_dict[s2.id] == "vencido"
    assert estados_dict[s3.id] == "por_vencer"


def test_crear_socio_dni_duplicado(db_session):
    plan = Plan(nombre="Mensual", meses=1, precio=1000.0, estado="activo")
    db_session.add(plan)
    db_session.commit()

    socio1 = SocioCreate(
        nombre="Juan",
        apellido="Perez",
        email="juan@perez.com",
        dni="12345678",
        telefono="12345678",
        fecha_inicio=date.today(),
        plan_id=plan.id,
    )
    crear_socio(db_session, socio1)

    socio2 = SocioCreate(
        nombre="Pedro",
        apellido="Gomez",
        email="pedro@gomez.com",
        dni="12345678",  # Duplicate DNI
        telefono="87654321",
        fecha_inicio=date.today(),
        plan_id=plan.id,
    )

    with pytest.raises(ValueError) as excinfo:
        crear_socio(db_session, socio2)
    assert "Ya existe un socio con este DNI" in str(excinfo.value)


def test_crear_socio_email_duplicado(db_session):
    plan = Plan(nombre="Mensual", meses=1, precio=1000.0, estado="activo")
    db_session.add(plan)
    db_session.commit()

    socio1 = SocioCreate(
        nombre="Juan",
        apellido="Perez",
        email="juan@perez.com",
        dni="12345678",
        telefono="12345678",
        fecha_inicio=date.today(),
        plan_id=plan.id,
    )
    crear_socio(db_session, socio1)

    socio2 = SocioCreate(
        nombre="Pedro",
        apellido="Gomez",
        email="juan@perez.com",  # Duplicate Email
        dni="87654321",
        telefono="87654321",
        fecha_inicio=date.today(),
        plan_id=plan.id,
    )

    with pytest.raises(ValueError) as excinfo:
        crear_socio(db_session, socio2)
    assert "Ya existe un socio con este correo electrónico" in str(excinfo.value)


def test_crear_socio_formatos_invalidos():
    # Invalid Nombre (numbers)
    with pytest.raises(ValidationError) as excinfo:
        SocioCreate(
            nombre="Juan123",
            apellido="Perez",
            email="juan@perez.com",
            dni="12345678",
            telefono="12345678",
        )
    assert "Solo puede contener letras, espacios, guiones o apóstrofes" in str(excinfo.value)

    # Invalid Apellido (symbols)
    with pytest.raises(ValidationError) as excinfo:
        SocioCreate(
            nombre="Juan",
            apellido="Perez$",
            email="juan@perez.com",
            dni="12345678",
            telefono="12345678",
        )
    assert "Solo puede contener letras, espacios, guiones o apóstrofes" in str(excinfo.value)

    # Invalid DNI (too short)
    with pytest.raises(ValidationError) as excinfo:
        SocioCreate(
            nombre="Juan",
            apellido="Perez",
            email="juan@perez.com",
            dni="12345",  # 5 digits (min 6)
            telefono="12345678",
        )
    assert "DNI inválido" in str(excinfo.value)

    # Invalid DNI (letters)
    with pytest.raises(ValidationError) as excinfo:
        SocioCreate(
            nombre="Juan",
            apellido="Perez",
            email="juan@perez.com",
            dni="1234567A",
            telefono="12345678",
        )
    assert "DNI inválido" in str(excinfo.value)

    # Invalid Telefono (too short)
    with pytest.raises(ValidationError) as excinfo:
        SocioCreate(
            nombre="Juan",
            apellido="Perez",
            email="juan@perez.com",
            dni="12345678",
            telefono="123",  # 3 digits (min 6)
        )
    assert "Teléfono inválido" in str(excinfo.value)

    # Invalid Telefono (invalid characters)
    with pytest.raises(ValidationError) as excinfo:
        SocioCreate(
            nombre="Juan",
            apellido="Perez",
            email="juan@perez.com",
            dni="12345678",
            telefono="1234567abc",
        )
    assert "Teléfono inválido" in str(excinfo.value)


def test_crear_socio_pago_inicial_excesivo(db_session):
    plan = Plan(nombre="Mensual", meses=1, precio=1000.0, estado="activo")
    db_session.add(plan)
    db_session.commit()

    socio_data = SocioCreate(
        nombre="Juan",
        apellido="Perez",
        email="juan@perez.com",
        dni="12345678",
        telefono="12345678",
        fecha_inicio=date.today(),
        plan_id=plan.id,
        monto_pago_inicial=1200.0,  # Greater than plan price (1000.0)
    )

    with pytest.raises(ValueError) as excinfo:
        crear_socio(db_session, socio_data)
    assert "no puede superar el precio del plan" in str(excinfo.value)


def test_crear_socio_pago_inicial_negativo(db_session):
    plan = Plan(nombre="Mensual", meses=1, precio=1000.0, estado="activo")
    db_session.add(plan)
    db_session.commit()

    socio_data = SocioCreate(
        nombre="Juan",
        apellido="Perez",
        email="juan@perez.com",
        dni="12345678",
        telefono="12345678",
        fecha_inicio=date.today(),
        plan_id=plan.id,
        monto_pago_inicial=-100.0,  # Negative
    )

    with pytest.raises(ValueError) as excinfo:
        crear_socio(db_session, socio_data)
    assert "no puede ser negativo" in str(excinfo.value)


def test_crear_socio_pago_inicial_sin_plan(db_session):
    socio_data = SocioCreate(
        nombre="Juan",
        apellido="Perez",
        email="juan@perez.com",
        dni="12345678",
        telefono="12345678",
        fecha_inicio=date.today(),
        plan_id=None,
        monto_pago_inicial=100.0,  # Pago inicial set but no plan
    )

    with pytest.raises(ValueError) as excinfo:
        crear_socio(db_session, socio_data)
    assert "sin seleccionar un plan" in str(excinfo.value)


def test_actualizar_socio_manual_estado_override(db_session):
    plan = Plan(nombre="Mensual", meses=1, precio=1000.0, estado="activo")
    db_session.add(plan)
    db_session.flush()

    s1 = Socio(nombre="Pedro", apellido="Pica", email="pedro@pica.com", dni="123", plan_id=plan.id, estado="activo")
    db_session.add(s1)
    db_session.flush()

    pago = Pago(socio_id=s1.id, monto=1000.0, fecha_vencimiento=date.today() + timedelta(days=30), estado="confirmado")
    db_session.add(pago)
    db_session.commit()

    # Check initially active
    assert s1.estado == "activo"

    # Manually update to inactivo
    update_data = SocioUpdate(estado="inactivo")
    actualizar_socio(db_session, s1.id, update_data)
    
    # Assert manual inactivo is preserved even though payment is Al día
    assert s1.estado == "inactivo"


