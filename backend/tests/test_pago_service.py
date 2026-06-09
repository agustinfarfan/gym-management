from datetime import date, timedelta
from decimal import Decimal
from app.models.plan import Plan
from app.models.socio import Socio
from app.models.pago import Pago
from app.schemas.pago import PagoCreate, PagoUpdate
from app.services.pago_service import (
    crear_pago,
    obtener_pagos,
    obtener_cuotas_pendientes,
    actualizar_pago,
)


def test_crear_pago_acumulativo_parcial_a_confirmado(db_session):
    plan = Plan(nombre="Mensual", meses=1, precio=1000.0, estado="activo")
    db_session.add(plan)
    db_session.flush()

    # Socio registers with a partial payment of 600 (leaves 400 debt)
    socio = Socio(nombre="Pedro", apellido="Pica", email="pedro@pica.com", dni="123", plan_id=plan.id, estado="activo")
    db_session.add(socio)
    db_session.flush()

    fecha_venc = date.today() + timedelta(days=30)
    pago_inicial = Pago(
        socio_id=socio.id,
        monto=Decimal("600.0"),
        fecha_vencimiento=fecha_venc,
        estado="parcial",
        metodo_pago="efectivo",
    )
    db_session.add(pago_inicial)
    db_session.commit()

    # Pedro pays the remaining 400
    pago_data = PagoCreate(
        socio_id=socio.id,
        monto=400.0,
        metodo_pago="efectivo",
        observaciones="Completado pago restante",
    )
    nuevo_pago = crear_pago(db_session, pago_data)

    assert nuevo_pago.estado == "confirmado"
    assert nuevo_pago.fecha_vencimiento == fecha_venc
    assert nuevo_pago.monto == 400.0


def test_crear_pago_siguiente_periodo(db_session):
    plan = Plan(nombre="Mensual", meses=1, precio=1000.0, estado="activo")
    db_session.add(plan)
    db_session.flush()

    # Socio has already fully paid the current period
    socio = Socio(nombre="Pedro", apellido="Pica", email="pedro@pica.com", dni="123", plan_id=plan.id, estado="activo")
    db_session.add(socio)
    db_session.flush()

    fecha_venc = date.today() + timedelta(days=10)
    pago_completo = Pago(
        socio_id=socio.id,
        monto=Decimal("1000.0"),
        fecha_vencimiento=fecha_venc,
        estado="confirmado",
        metodo_pago="efectivo",
    )
    db_session.add(pago_completo)
    db_session.commit()

    # Pedro pays 1000 for the next period
    pago_data = PagoCreate(
        socio_id=socio.id,
        monto=1000.0,
        metodo_pago="efectivo",
        observaciones="Pago próximo mes adelantado",
    )
    nuevo_pago = crear_pago(db_session, pago_data)

    assert nuevo_pago.estado == "confirmado"
    # Expiration should have advanced by 1 month (approx 30 days depending on the calendar)
    assert nuevo_pago.fecha_vencimiento > fecha_venc
    assert nuevo_pago.monto == 1000.0


def test_obtener_pagos_filtros(db_session):
    p1 = Pago(socio_id=1, monto=Decimal("1000"), estado="confirmado", fecha_pago=date.today())
    p2 = Pago(socio_id=2, monto=Decimal("500"), estado="parcial", fecha_pago=date.today() - timedelta(days=2))
    db_session.add_all([p1, p2])
    db_session.commit()

    # All
    pagos = obtener_pagos(db_session)
    assert len(pagos) == 2

    # State filter
    pagos_parciales = obtener_pagos(db_session, estado="parcial")
    assert len(pagos_parciales) == 1
    assert pagos_parciales[0].monto == 500.0

    # Date filter
    pagos_desde = obtener_pagos(db_session, fecha_desde=date.today() - timedelta(days=1))
    assert len(pagos_desde) == 1
    assert pagos_desde[0].socio_id == 1


def test_obtener_cuotas_pendientes(db_session):
    plan = Plan(nombre="Mensual", meses=1, precio=1000.0, estado="activo")
    db_session.add(plan)
    db_session.flush()

    # Socio with pending cuota
    s1 = Socio(nombre="Pedro", apellido="Pica", email="pedro@pica.com", dni="123", plan_id=plan.id, estado="activo")
    db_session.add(s1)
    db_session.flush()

    fecha_venc = date.today() - timedelta(days=2) # Vencido
    pago_parcial = Pago(
        socio_id=s1.id,
        monto=Decimal("400.0"),
        fecha_vencimiento=fecha_venc,
        estado="parcial",
        metodo_pago="efectivo",
    )
    db_session.add(pago_parcial)
    db_session.commit()

    pendientes = obtener_cuotas_pendientes(db_session)
    assert len(pendientes) == 1
    assert pendientes[0]["socio_id"] == s1.id
    assert pendientes[0]["monto_faltante"] == 600.0
    assert pendientes[0]["estado_cuota"] == "en_deuda"


def test_actualizar_pago(db_session):
    pago = Pago(socio_id=1, monto=Decimal("1000"), estado="confirmado")
    db_session.add(pago)
    db_session.commit()

    update_data = PagoUpdate(observaciones="Comentario modificado")
    updated = actualizar_pago(db_session, pago.id, update_data)
    assert updated is not None
    assert updated.observaciones == "Comentario modificado"
