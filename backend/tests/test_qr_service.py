"""
test_qr_service.py
Tests unitarios para el módulo de QR del edificio.

Cubre:
  1. Consulta de QR vigente (sin y con registro).
  2. Guardado de QR (upsert).
  3. Elegibilidad de socios (al_dia / por_vencer vs vencido).
  4. Despacho completo: mocks de envio_qr_por_mail.
  5. Bloqueo de socios morosos.
  6. Comportamiento cuando no hay QR vigente al despachar.
  7. Mock de smtplib cuando SMTP_ENABLED=True.
"""
import os
import pytest
from datetime import date, timedelta
from unittest.mock import patch, MagicMock, mock_open

from app.models.socio import Socio
from app.models.pago import Pago
from app.models.plan import Plan
from app.models.qr_edificio import QREdificio
from app.services import qr_service


# ─────────────────────────────────────────────────────────────────────────────
# Helpers para crear socios de prueba con estado de cuota determinado
# ─────────────────────────────────────────────────────────────────────────────

def _crear_socio_con_cuota(db, nombre, email, dni, estado_cuota):
    """
    Crea un socio activo con un plan y un pago cuya fecha de vencimiento
    produce el estado_cuota deseado:
      - 'al_dia':      vencimiento en +15 días, pago completo
      - 'por_vencer':  vencimiento en +3 días, pago completo
      - 'vencido':     vencimiento en -1 día, pago completo (cuota vencida)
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
        estado="activo",
        plan_id=plan.id,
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
# 1. obtener_qr_vigente
# ─────────────────────────────────────────────────────────────────────────────

def test_obtener_qr_vigente_sin_qr(db_session):
    """Con la base vacía debe retornar None."""
    resultado = qr_service.obtener_qr_vigente(db_session)
    assert resultado is None


def test_obtener_qr_vigente_con_qr(db_session):
    """Tras insertar un registro debe retornarlo."""
    qr = QREdificio(
        ruta_archivo="uploads/qr/edificio_qr.png",
        nombre_original="mi_qr.png",
        subido_por="admin@gimnasio.com",
    )
    db_session.add(qr)
    db_session.commit()

    resultado = qr_service.obtener_qr_vigente(db_session)
    assert resultado is not None
    assert resultado.nombre_original == "mi_qr.png"
    assert resultado.subido_por == "admin@gimnasio.com"


# ─────────────────────────────────────────────────────────────────────────────
# 2. guardar_qr (upsert)
# ─────────────────────────────────────────────────────────────────────────────

def test_guardar_qr_crea_registro(db_session, tmp_path):
    """Si no hay QR previo, debe crear un nuevo registro."""
    contenido = b"\x89PNG\r\n\x1a\n" + b"\x00" * 100  # minimal PNG-like bytes

    with patch.object(qr_service, "UPLOAD_DIR", str(tmp_path)):
        qr = qr_service.guardar_qr(
            db=db_session,
            contenido_bytes=contenido,
            nombre_original="nuevo.png",
            extension=".png",
            admin_email="admin@test.com",
        )

    assert qr.id is not None
    assert qr.nombre_original == "nuevo.png"
    assert qr.subido_por == "admin@test.com"
    assert db_session.query(QREdificio).count() == 1


def test_guardar_qr_reemplaza_existente(db_session, tmp_path):
    """Si ya existe un QR, debe actualizar el registro (upsert) sin duplicar."""
    contenido = b"\x89PNG" + b"\x00" * 50

    with patch.object(qr_service, "UPLOAD_DIR", str(tmp_path)):
        qr1 = qr_service.guardar_qr(db_session, contenido, "v1.png", ".png", "admin@test.com")
        qr2 = qr_service.guardar_qr(db_session, contenido, "v2.png", ".png", "admin@test.com")

    assert db_session.query(QREdificio).count() == 1, "Debe existir solo un registro"
    assert qr2.nombre_original == "v2.png"
    assert qr1.id == qr2.id


# ─────────────────────────────────────────────────────────────────────────────
# 3. obtener_socios_elegibles
# ─────────────────────────────────────────────────────────────────────────────

def test_obtener_socios_elegibles_solo_retorna_al_dia_y_por_vencer(db_session):
    """Solo socios al_dia y por_vencer son elegibles; vencidos son bloqueados."""
    _crear_socio_con_cuota(db_session, "Juan",  "juan@test.com",  "11111111", "al_dia")
    _crear_socio_con_cuota(db_session, "Maria", "maria@test.com", "22222222", "por_vencer")
    _crear_socio_con_cuota(db_session, "Pedro", "pedro@test.com", "33333333", "vencido")

    elegibles, bloqueados = qr_service.obtener_socios_elegibles(db_session)

    nombres_elegibles = {s["nombre"] for s in elegibles}
    nombres_bloqueados = {s["nombre"] for s in bloqueados}

    assert "Juan" in nombres_elegibles
    assert "Maria" in nombres_elegibles
    assert "Pedro" not in nombres_elegibles

    assert "Pedro" in nombres_bloqueados
    assert "Juan" not in nombres_bloqueados
    assert "Maria" not in nombres_bloqueados


def test_obtener_socios_elegibles_todos_morosos(db_session):
    """Si todos están morosos, elegibles debe ser vacío."""
    _crear_socio_con_cuota(db_session, "Ana",   "ana@test.com",   "44444444", "vencido")
    _crear_socio_con_cuota(db_session, "Luis",  "luis@test.com",  "55555555", "vencido")

    elegibles, bloqueados = qr_service.obtener_socios_elegibles(db_session)

    assert len(elegibles) == 0
    assert len(bloqueados) == 2


def test_obtener_socios_elegibles_sin_socios(db_session):
    """Con BD vacía, ambas listas deben estar vacías."""
    elegibles, bloqueados = qr_service.obtener_socios_elegibles(db_session)
    assert elegibles == []
    assert bloqueados == []


# ─────────────────────────────────────────────────────────────────────────────
# 4. despachar_qr_a_socios
# ─────────────────────────────────────────────────────────────────────────────

def test_despachar_qr_sin_qr_vigente(db_session):
    """Sin QR en BD debe retornar contadores en cero y no intentar envíos."""
    resultado = qr_service.despachar_qr_a_socios(db_session)

    assert resultado["enviados"] == 0
    assert resultado["bloqueados"] == 0
    assert resultado["total_elegibles"] == 0


def test_despachar_qr_envia_a_elegibles(db_session, tmp_path):
    """Verifica que se llama a enviar_qr_por_mail una vez por socio elegible."""
    # Crear QR vigente
    qr = QREdificio(
        ruta_archivo="uploads/qr/edificio_qr.png",
        nombre_original="test.png",
        subido_por="admin@gimnasio.com",
    )
    db_session.add(qr)
    db_session.commit()

    # Crear socios
    _crear_socio_con_cuota(db_session, "Juan",  "juan@test.com",  "11111111", "al_dia")
    _crear_socio_con_cuota(db_session, "Maria", "maria@test.com", "22222222", "por_vencer")
    _crear_socio_con_cuota(db_session, "Pedro", "pedro@test.com", "33333333", "vencido")

    with patch.object(qr_service, "enviar_qr_por_mail", return_value=True) as mock_mail:
        resultado = qr_service.despachar_qr_a_socios(db_session)

    assert mock_mail.call_count == 2, "Debe llamarse solo a los 2 socios elegibles"
    assert resultado["enviados"] == 2
    assert resultado["bloqueados"] == 1
    assert resultado["total_elegibles"] == 2
    assert len(resultado["errores"]) == 0


def test_despachar_qr_bloquea_morosos(db_session):
    """Los socios con cuota vencida deben aparecer en socios_bloqueados."""
    qr = QREdificio(
        ruta_archivo="uploads/qr/edificio_qr.png",
        nombre_original="test.png",
        subido_por="admin@test.com",
    )
    db_session.add(qr)
    db_session.commit()

    _crear_socio_con_cuota(db_session, "Moroso1", "moroso1@test.com", "66666661", "vencido")
    _crear_socio_con_cuota(db_session, "Moroso2", "moroso2@test.com", "66666662", "vencido")

    with patch.object(qr_service, "enviar_qr_por_mail", return_value=True):
        resultado = qr_service.despachar_qr_a_socios(db_session)

    assert resultado["enviados"] == 0
    assert resultado["bloqueados"] == 2
    nombres_bloqueados = {s["nombre"] for s in resultado["socios_bloqueados"]}
    assert "Moroso1" in nombres_bloqueados
    assert "Moroso2" in nombres_bloqueados


def test_despachar_qr_registra_errores_de_envio(db_session):
    """Si el envío falla, el socio debe aparecer en errores y no en enviados."""
    qr = QREdificio(
        ruta_archivo="uploads/qr/edificio_qr.png",
        nombre_original="test.png",
        subido_por="admin@test.com",
    )
    db_session.add(qr)
    db_session.commit()

    _crear_socio_con_cuota(db_session, "Falla", "falla@test.com", "77777777", "al_dia")

    with patch.object(qr_service, "enviar_qr_por_mail", return_value=False):
        resultado = qr_service.despachar_qr_a_socios(db_session)

    assert resultado["enviados"] == 0
    assert len(resultado["errores"]) == 1
    assert resultado["errores"][0]["nombre"] == "Falla"


# ─────────────────────────────────────────────────────────────────────────────
# 5. enviar_qr_por_mail – mock de smtplib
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
        )

    assert resultado is True


def test_enviar_mail_habilitado_llama_smtp(tmp_path):
    """Con SMTP_ENABLED=True debe invocar smtplib.SMTP con los parámetros correctos."""
    # Crear archivo de imagen temporal para adjuntar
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
        )

    assert resultado is True
    mock_smtp_cls.assert_called_once_with("smtp.gmail.com", 587)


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
