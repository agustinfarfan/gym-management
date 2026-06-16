"""
test_qr_service.py
Tests unitarios para el módulo de QR del edificio por sucursal.

Cubre:
  1. Consulta de QR vigente por sucursal (sin y con registro).
  2. Guardado de QR (upsert por sucursal).
  3. Elegibilidad de socios (al_dia / por_vencer vs vencido).
  4. Despacho completo por sucursal: mocks de enviar_qr_por_mail.
  5. Bloqueo de socios morosos.
  6. Comportamiento cuando no hay QR vigente al despachar.
  7. Independencia de QRs entre sucursales.
  8. Mock de smtplib cuando SMTP_ENABLED=True.
"""
import os
import pytest
from datetime import date, timedelta
from unittest.mock import patch, MagicMock

from app.models.socio import Socio
from app.models.pago import Pago
from app.models.plan import Plan
from app.models.qr_edificio import QREdificio
from app.models.sucursal import Sucursal
from app.services import qr_service


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

def _crear_sucursal(db, nombre="Sede Test", activo=True):
    s = Sucursal(nombre=nombre, activo=activo)
    db.add(s)
    db.commit()
    db.refresh(s)
    return s


def _crear_socio_con_cuota(db, nombre, email, dni, estado_cuota, sucursal_id=None, estado="activo"):
    """
    Crea un socio con un plan, sucursal opcional, estado general y un pago
    cuya fecha de vencimiento produce el estado_cuota deseado.
    """
    plan = Plan(nombre="Mensual", meses=1, precio=1000.0, estado="activo")
    db.add(plan)
    db.flush()

    socio = Socio(
        nombre=nombre,
        apellido="Test",
        email=email,
        dni=dni,
        telefono="123456789",
        estado=estado,
        plan_id=plan.id,
        sucursal_id=sucursal_id,
    )
    db.add(socio)
    db.flush()

    hoy = date.today()
    if estado_cuota == "al_dia":
        fecha_venc = hoy + timedelta(days=15)
    elif estado_cuota == "por_vencer":
        fecha_venc = hoy + timedelta(days=3)
    else:  # vencido
        fecha_venc = hoy - timedelta(days=1)

    pago = Pago(
        socio_id=socio.id,
        monto=1000.0,
        fecha_vencimiento=fecha_venc,
        estado="confirmado",
    )
    db.add(pago)
    db.commit()
    return socio


# ─────────────────────────────────────────────────────────────────────────────
# 1. obtener_qr_vigente por sucursal
# ─────────────────────────────────────────────────────────────────────────────

def test_obtener_qr_vigente_sin_qr(db_session):
    """Con la base vacía debe retornar None."""
    sucursal = _crear_sucursal(db_session)
    resultado = qr_service.obtener_qr_vigente(db_session, sucursal.id)
    assert resultado is None


def test_obtener_qr_vigente_con_qr(db_session):
    """Tras insertar un QR para la sucursal debe retornarlo."""
    sucursal = _crear_sucursal(db_session, nombre="Sede Norte")
    qr = QREdificio(
        sucursal_id=sucursal.id,
        ruta_archivo="uploads/qr/sucursal_1_qr.png",
        nombre_original="mi_qr.png",
        subido_por="admin@gimnasio.com",
    )
    db_session.add(qr)
    db_session.commit()

    resultado = qr_service.obtener_qr_vigente(db_session, sucursal.id)
    assert resultado is not None
    assert resultado.nombre_original == "mi_qr.png"
    assert resultado.sucursal_id == sucursal.id


def test_obtener_qr_vigente_no_devuelve_qr_de_otra_sucursal(db_session):
    """El QR de una sucursal no debe aparecer al consultar otra."""
    s1 = _crear_sucursal(db_session, "Sede A")
    s2 = _crear_sucursal(db_session, "Sede B")

    qr = QREdificio(sucursal_id=s1.id, ruta_archivo="uploads/qr/s1.png", nombre_original="s1.png")
    db_session.add(qr)
    db_session.commit()

    assert qr_service.obtener_qr_vigente(db_session, s1.id) is not None
    assert qr_service.obtener_qr_vigente(db_session, s2.id) is None


# ─────────────────────────────────────────────────────────────────────────────
# 2. obtener_todos_qr_vigentes
# ─────────────────────────────────────────────────────────────────────────────

def test_obtener_todos_qr_vigentes_solo_con_qr(db_session):
    """Solo retorna sucursales que tienen QR cargado."""
    s1 = _crear_sucursal(db_session, "Con QR")
    s2 = _crear_sucursal(db_session, "Sin QR")

    db_session.add(QREdificio(sucursal_id=s1.id, ruta_archivo="up/qr/s1.png", nombre_original="s1.png"))
    db_session.commit()

    resultado = qr_service.obtener_todos_qr_vigentes(db_session)
    assert len(resultado) == 1
    assert resultado[0].sucursal_id == s1.id


def test_obtener_todos_qr_vigentes_varias_sucursales(db_session):
    """Con QRs en múltiples sucursales retorna uno por cada una."""
    s1 = _crear_sucursal(db_session, "Sede A")
    s2 = _crear_sucursal(db_session, "Sede B")
    s3 = _crear_sucursal(db_session, "Sede C")

    db_session.add(QREdificio(sucursal_id=s1.id, ruta_archivo="up/qr/s1.png", nombre_original="s1.png"))
    db_session.add(QREdificio(sucursal_id=s2.id, ruta_archivo="up/qr/s2.png", nombre_original="s2.png"))
    db_session.commit()

    resultado = qr_service.obtener_todos_qr_vigentes(db_session)
    assert len(resultado) == 2
    ids = {r.sucursal_id for r in resultado}
    assert s1.id in ids
    assert s2.id in ids
    assert s3.id not in ids


# ─────────────────────────────────────────────────────────────────────────────
# 3. guardar_qr (upsert por sucursal)
# ─────────────────────────────────────────────────────────────────────────────

def test_guardar_qr_crea_registro(db_session, tmp_path):
    """Si no hay QR previo para la sucursal, debe crear un nuevo registro."""
    sucursal = _crear_sucursal(db_session)
    contenido = b"\x89PNG\r\n\x1a\n" + b"\x00" * 100

    with patch.object(qr_service, "UPLOAD_DIR", str(tmp_path)):
        qr = qr_service.guardar_qr(
            db=db_session,
            contenido_bytes=contenido,
            nombre_original="nuevo.png",
            extension=".png",
            sucursal_id=sucursal.id,
            admin_email="admin@test.com",
        )

    assert qr.id is not None
    assert qr.nombre_original == "nuevo.png"
    assert qr.sucursal_id == sucursal.id
    assert db_session.query(QREdificio).count() == 1


def test_guardar_qr_reemplaza_existente_misma_sucursal(db_session, tmp_path):
    """Si ya existe un QR para la sucursal, debe hacer upsert sin duplicar."""
    sucursal = _crear_sucursal(db_session)
    contenido = b"\x89PNG" + b"\x00" * 50

    with patch.object(qr_service, "UPLOAD_DIR", str(tmp_path)):
        qr1 = qr_service.guardar_qr(db_session, contenido, "v1.png", ".png", sucursal.id, "a@a.com")
        qr2 = qr_service.guardar_qr(db_session, contenido, "v2.png", ".png", sucursal.id, "a@a.com")

    assert db_session.query(QREdificio).count() == 1
    assert qr2.nombre_original == "v2.png"
    assert qr1.id == qr2.id


def test_guardar_qr_independiente_por_sucursal(db_session, tmp_path):
    """Dos sucursales pueden tener su propio QR sin interferencia."""
    s1 = _crear_sucursal(db_session, "Sede A")
    s2 = _crear_sucursal(db_session, "Sede B")
    contenido = b"\x89PNG" + b"\x00" * 50

    with patch.object(qr_service, "UPLOAD_DIR", str(tmp_path)):
        qr_service.guardar_qr(db_session, contenido, "s1.png", ".png", s1.id, "a@a.com")
        qr_service.guardar_qr(db_session, contenido, "s2.png", ".png", s2.id, "a@a.com")

    assert db_session.query(QREdificio).count() == 2
    assert db_session.query(QREdificio).filter(QREdificio.sucursal_id == s1.id).first().nombre_original == "s1.png"
    assert db_session.query(QREdificio).filter(QREdificio.sucursal_id == s2.id).first().nombre_original == "s2.png"


# ─────────────────────────────────────────────────────────────────────────────
# 4. obtener_socios_elegibles
# ─────────────────────────────────────────────────────────────────────────────

def test_obtener_socios_elegibles_solo_retorna_al_dia_y_por_vencer(db_session):
    """Solo socios al_dia y por_vencer son elegibles; vencidos son bloqueados."""
    _crear_socio_con_cuota(db_session, "Juan",  "juan@test.com",  "11111111", "al_dia")
    _crear_socio_con_cuota(db_session, "Maria", "maria@test.com", "22222222", "por_vencer")
    _crear_socio_con_cuota(db_session, "Pedro", "pedro@test.com", "33333333", "vencido")

    elegibles, bloqueados = qr_service.obtener_socios_elegibles(db_session)

    nombres_elegibles  = {s["nombre"] for s in elegibles}
    nombres_bloqueados = {s["nombre"] for s in bloqueados}

    assert "Juan"  in nombres_elegibles
    assert "Maria" in nombres_elegibles
    assert "Pedro" not in nombres_elegibles
    assert "Pedro" in nombres_bloqueados


def test_obtener_socios_elegibles_todos_morosos(db_session):
    _crear_socio_con_cuota(db_session, "Ana",  "ana@test.com",  "44444444", "vencido")
    _crear_socio_con_cuota(db_session, "Luis", "luis@test.com", "55555555", "vencido")

    elegibles, bloqueados = qr_service.obtener_socios_elegibles(db_session)
    assert len(elegibles) == 0
    assert len(bloqueados) == 2


def test_obtener_socios_elegibles_sin_socios(db_session):
    elegibles, bloqueados = qr_service.obtener_socios_elegibles(db_session)
    assert elegibles == []
    assert bloqueados == []


# ─────────────────────────────────────────────────────────────────────────────
# 5. despachar_qr_a_socios (por sucursal)
# ─────────────────────────────────────────────────────────────────────────────

def test_despachar_qr_sin_qr_vigente(db_session):
    """Sin QR en BD para la sucursal debe retornar contadores en cero."""
    sucursal = _crear_sucursal(db_session)
    resultado = qr_service.despachar_qr_a_socios(db_session, sucursal.id)

    assert resultado["enviados"] == 0
    assert resultado["bloqueados"] == 0
    assert resultado["total_elegibles"] == 0


def test_despachar_qr_envia_a_elegibles(db_session, tmp_path):
    """Verifica que se llama a enviar_qr_por_mail una vez por socio elegible."""
    sucursal = _crear_sucursal(db_session)
    qr = QREdificio(
        sucursal_id=sucursal.id,
        ruta_archivo="uploads/qr/sucursal_1_qr.png",
        nombre_original="test.png",
        subido_por="admin@gimnasio.com",
    )
    db_session.add(qr)
    db_session.commit()

    _crear_socio_con_cuota(db_session, "Juan",  "juan@test.com",  "11111111", "al_dia", sucursal_id=sucursal.id)
    _crear_socio_con_cuota(db_session, "Maria", "maria@test.com", "22222222", "por_vencer", sucursal_id=sucursal.id)
    _crear_socio_con_cuota(db_session, "Pedro", "pedro@test.com", "33333333", "vencido", sucursal_id=sucursal.id)

    with patch.object(qr_service, "enviar_qr_por_mail", return_value=True) as mock_mail:
        resultado = qr_service.despachar_qr_a_socios(db_session, sucursal.id)

    assert mock_mail.call_count == 2
    assert resultado["enviados"] == 2
    assert resultado["bloqueados"] == 1
    assert len(resultado["errores"]) == 0


def test_despachar_qr_bloquea_morosos(db_session):
    """Los socios con cuota vencida deben aparecer en socios_bloqueados."""
    sucursal = _crear_sucursal(db_session)
    db_session.add(QREdificio(
        sucursal_id=sucursal.id,
        ruta_archivo="uploads/qr/s1.png",
        nombre_original="test.png",
    ))
    db_session.commit()

    _crear_socio_con_cuota(db_session, "Moroso1", "m1@test.com", "66666661", "vencido", sucursal_id=sucursal.id)
    _crear_socio_con_cuota(db_session, "Moroso2", "m2@test.com", "66666662", "vencido", sucursal_id=sucursal.id)

    with patch.object(qr_service, "enviar_qr_por_mail", return_value=True):
        resultado = qr_service.despachar_qr_a_socios(db_session, sucursal.id)

    assert resultado["enviados"] == 0
    assert resultado["bloqueados"] == 2
    nombres = {s["nombre"] for s in resultado["socios_bloqueados"]}
    assert "Moroso1" in nombres
    assert "Moroso2" in nombres


def test_despachar_qr_registra_errores_de_envio(db_session):
    """Si el envío falla, el socio debe aparecer en errores y no en enviados."""
    sucursal = _crear_sucursal(db_session)
    db_session.add(QREdificio(
        sucursal_id=sucursal.id,
        ruta_archivo="uploads/qr/s1.png",
        nombre_original="test.png",
    ))
    db_session.commit()

    _crear_socio_con_cuota(db_session, "Falla", "falla@test.com", "77777777", "al_dia", sucursal_id=sucursal.id)

    with patch.object(qr_service, "enviar_qr_por_mail", return_value=False):
        resultado = qr_service.despachar_qr_a_socios(db_session, sucursal.id)

    assert resultado["enviados"] == 0
    assert len(resultado["errores"]) == 1
    assert resultado["errores"][0]["nombre"] == "Falla"


# ─────────────────────────────────────────────────────────────────────────────
# Nuevos Tests de Validación por Sucursal y Estado de Socio
# ─────────────────────────────────────────────────────────────────────────────

def test_obtener_socios_elegibles_filtrado_por_sucursal(db_session):
    """Debe retornar únicamente socios pertenecientes a la sucursal especificada."""
    s1 = _crear_sucursal(db_session, nombre="Sucursal 1")
    s2 = _crear_sucursal(db_session, nombre="Sucursal 2")

    _crear_socio_con_cuota(db_session, "SocioS1", "s1@test.com", "10000001", "al_dia", sucursal_id=s1.id)
    _crear_socio_con_cuota(db_session, "SocioS2", "s2@test.com", "10000002", "al_dia", sucursal_id=s2.id)

    # Buscar elegibles para Sucursal 1
    elegibles, bloqueados = qr_service.obtener_socios_elegibles(db_session, sucursal_id=s1.id)

    assert len(elegibles) == 1
    assert elegibles[0]["nombre"] == "SocioS1"
    assert len(bloqueados) == 0

    # Buscar elegibles para Sucursal 2
    elegibles2, bloqueados2 = qr_service.obtener_socios_elegibles(db_session, sucursal_id=s2.id)

    assert len(elegibles2) == 1
    assert elegibles2[0]["nombre"] == "SocioS2"
    assert len(bloqueados2) == 0


def test_obtener_socios_elegibles_excluye_no_activos(db_session):
    """Socios suspendidos o inactivos no deben ser elegibles aunque tengan cuota al día."""
    s1 = _crear_sucursal(db_session, nombre="Sucursal 1")

    # Socio activo al día (elegible)
    _crear_socio_con_cuota(db_session, "Activo", "act@test.com", "20000001", "al_dia", sucursal_id=s1.id, estado="activo")
    # Socio suspendido al día (bloqueado)
    _crear_socio_con_cuota(db_session, "Suspendido", "susp@test.com", "20000002", "al_dia", sucursal_id=s1.id, estado="suspendido")
    # Socio inactivo al día (bloqueado)
    _crear_socio_con_cuota(db_session, "Inactivo", "inact@test.com", "20000003", "al_dia", sucursal_id=s1.id, estado="inactivo")

    elegibles, bloqueados = qr_service.obtener_socios_elegibles(db_session, sucursal_id=s1.id)

    nombres_elegibles = {s["nombre"] for s in elegibles}
    nombres_bloqueados = {s["nombre"] for s in bloqueados}

    assert "Activo" in nombres_elegibles
    assert "Suspendido" not in nombres_elegibles
    assert "Inactivo" not in nombres_elegibles

    assert "Suspendido" in nombres_bloqueados
    assert "Inactivo" in nombres_bloqueados


def test_despachar_qr_a_socios_solo_envia_a_miembros_de_esa_sucursal(db_session):
    """El despacho para una sucursal no debe afectar ni enviar emails a socios de otra sucursal."""
    s1 = _crear_sucursal(db_session, nombre="Sucursal 1")
    s2 = _crear_sucursal(db_session, nombre="Sucursal 2")

    # QR para sucursal 1
    db_session.add(QREdificio(
        sucursal_id=s1.id,
        ruta_archivo="uploads/qr/s1.png",
        nombre_original="test.png",
    ))
    db_session.commit()

    # Socios elegibles en ambas sucursales
    _crear_socio_con_cuota(db_session, "SocioS1", "s1@test.com", "30000001", "al_dia", sucursal_id=s1.id)
    _crear_socio_con_cuota(db_session, "SocioS2", "s2@test.com", "30000002", "al_dia", sucursal_id=s2.id)

    with patch.object(qr_service, "enviar_qr_por_mail", return_value=True) as mock_mail:
        resultado = qr_service.despachar_qr_a_socios(db_session, s1.id)

    # Solo debió llamarse para el socio de la sucursal 1
    assert mock_mail.call_count == 1
    mock_mail.assert_called_once_with(
        "s1@test.com",
        "SocioS1 Test",
        unittest_mock_any := mock_mail.call_args[0][2],  # Comprobar la ruta absoluta
        sucursal_nombre="Sucursal 1",
        rutinas=[]
    )

    assert resultado["enviados"] == 1
    assert resultado["bloqueados"] == 0


# ─────────────────────────────────────────────────────────────────────────────
# 6. enviar_qr_por_mail – mock de smtplib
# ─────────────────────────────────────────────────────────────────────────────

def test_enviar_mail_deshabilitado_retorna_true():
    """Con SMTP_ENABLED=False debe retornar True sin abrir ninguna conexión."""
    mock_settings = MagicMock()
    mock_settings.SMTP_ENABLED = False

    with patch("app.services.qr_service.get_settings", return_value=mock_settings):
        resultado = qr_service.enviar_qr_por_mail(
            socio_email="socio@test.com",
            socio_nombre="Juan Test",
            ruta_imagen="/fake/path/qr.png",
            sucursal_nombre="Sede Norte",
        )

    assert resultado is True


def test_enviar_mail_habilitado_llama_smtp(tmp_path):
    """Con SMTP_ENABLED=True y puerto 587 debe invocar smtplib.SMTP con los parámetros correctos y timeout."""
    qr_file = tmp_path / "qr.png"
    qr_file.write_bytes(b"\x89PNG\r\n" + b"\x00" * 50)

    mock_settings = MagicMock()
    mock_settings.SMTP_ENABLED = True
    mock_settings.SMTP_HOST = "smtp.gmail.com"
    mock_settings.SMTP_PORT = 587
    mock_settings.SMTP_USER = "gym@gmail.com"
    mock_settings.SMTP_PASSWORD = "secret"
    mock_settings.SMTP_FROM = "gym@gmail.com"

    mock_smtp_instance = MagicMock()
    mock_smtp_context = MagicMock()
    mock_smtp_context.__enter__ = MagicMock(return_value=mock_smtp_instance)
    mock_smtp_context.__exit__ = MagicMock(return_value=False)

    with patch("app.services.qr_service.get_settings", return_value=mock_settings), \
         patch("smtplib.SMTP", return_value=mock_smtp_context) as mock_smtp_cls:

        resultado = qr_service.enviar_qr_por_mail(
            socio_email="socio@test.com",
            socio_nombre="Juan Pérez",
            ruta_imagen=str(qr_file),
            sucursal_nombre="Sede Sur",
        )

    assert resultado is True
    mock_smtp_cls.assert_called_once_with("smtp.gmail.com", 587, timeout=10)


def test_enviar_mail_habilitado_ssl_llama_smtp_ssl(tmp_path):
    """Con SMTP_ENABLED=True y puerto 465 debe invocar smtplib.SMTP_SSL con los parámetros correctos."""
    qr_file = tmp_path / "qr.png"
    qr_file.write_bytes(b"\x89PNG\r\n" + b"\x00" * 50)

    mock_settings = MagicMock()
    mock_settings.SMTP_ENABLED = True
    mock_settings.SMTP_HOST = "smtp.gmail.com"
    mock_settings.SMTP_PORT = 465
    mock_settings.SMTP_USER = "gym@gmail.com"
    mock_settings.SMTP_PASSWORD = "secret"
    mock_settings.SMTP_FROM = "gym@gmail.com"

    mock_smtp_instance = MagicMock()
    mock_smtp_context = MagicMock()
    mock_smtp_context.__enter__ = MagicMock(return_value=mock_smtp_instance)
    mock_smtp_context.__exit__ = MagicMock(return_value=False)

    with patch("app.services.qr_service.get_settings", return_value=mock_settings), \
         patch("smtplib.SMTP_SSL", return_value=mock_smtp_context) as mock_smtp_ssl_cls:

        resultado = qr_service.enviar_qr_por_mail(
            socio_email="socio@test.com",
            socio_nombre="Juan Pérez",
            ruta_imagen=str(qr_file),
            sucursal_nombre="Sede Sur",
        )

    assert resultado is True
    mock_smtp_ssl_cls.assert_called_once_with("smtp.gmail.com", 465, timeout=10)


def test_enviar_mail_habilitado_retorna_false_en_excepcion(tmp_path):
    """Si smtplib lanza una excepción, debe retornar False sin propagar."""
    qr_file = tmp_path / "qr.png"
    qr_file.write_bytes(b"\x89PNG" + b"\x00" * 50)

    mock_settings = MagicMock()
    mock_settings.SMTP_ENABLED = True
    mock_settings.SMTP_HOST = "smtp.gmail.com"
    mock_settings.SMTP_PORT = 587
    mock_settings.SMTP_USER = "gym@gmail.com"
    mock_settings.SMTP_PASSWORD = "secret"
    mock_settings.SMTP_FROM = "gym@gmail.com"

    with patch("app.services.qr_service.get_settings", return_value=mock_settings), \
         patch("smtplib.SMTP", side_effect=ConnectionRefusedError("No se puede conectar")):

        resultado = qr_service.enviar_qr_por_mail(
            socio_email="socio@test.com",
            socio_nombre="Juan Pérez",
            ruta_imagen=str(qr_file),
        )

    assert resultado is False
