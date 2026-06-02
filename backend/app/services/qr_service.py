"""
qr_service.py
Servicio para gestión del QR de acceso al edificio y despacho de correos.

Responsabilidades:
  1. Mantener el único QR vigente (upsert).
  2. Determinar qué socios son elegibles para recibir el QR por mail.
  3. Enviar el mail con el QR adjunto via SMTP.
  4. Orquestar el despacho completo y retornar un reporte.
"""
import os
import shutil
import smtplib
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email.mime.text import MIMEText
from email import encoders
from typing import Optional

from sqlalchemy.orm import Session

from app.models.qr_edificio import QREdificio
from app.config import get_settings

logger = logging.getLogger(__name__)

# Directorio de almacenamiento del QR dentro del backend
UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "uploads", "qr")
QR_FILENAME = "edificio_qr"  # nombre base sin extensión


# ─────────────────────────────────────────────────────────────────────────────
# Consulta y persistencia del QR vigente
# ─────────────────────────────────────────────────────────────────────────────

def obtener_qr_vigente(db: Session) -> Optional[QREdificio]:
    """Retorna el único registro de QR vigente, o None si no existe."""
    return db.query(QREdificio).first()


def guardar_qr(
    db: Session,
    contenido_bytes: bytes,
    nombre_original: str,
    extension: str,
    admin_email: Optional[str] = None,
) -> QREdificio:
    """
    Persiste el nuevo QR en disco (sobrescribiendo el anterior) y actualiza/crea
    el registro en la base de datos.

    Args:
        db: Sesión de base de datos.
        contenido_bytes: Contenido binario del archivo de imagen.
        nombre_original: Nombre original del archivo subido por el admin.
        extension: Extensión del archivo (p.ej. '.png').
        admin_email: Email del administrador que realiza la subida.

    Returns:
        El registro QREdificio actualizado/creado.
    """
    os.makedirs(UPLOAD_DIR, exist_ok=True)

    # Nombre de archivo fijo (sobrescribe el anterior)
    filename = f"{QR_FILENAME}{extension}"
    ruta_completa = os.path.join(UPLOAD_DIR, filename)

    # Escribir a disco
    with open(ruta_completa, "wb") as f:
        f.write(contenido_bytes)

    # Ruta relativa para guardar en BD
    ruta_relativa = os.path.join("uploads", "qr", filename).replace("\\", "/")

    # Upsert: si ya existe el registro lo actualiza, sino lo crea
    qr_existente = db.query(QREdificio).first()
    if qr_existente:
        qr_existente.ruta_archivo = ruta_relativa
        qr_existente.nombre_original = nombre_original
        qr_existente.subido_por = admin_email
        db.commit()
        db.refresh(qr_existente)
        return qr_existente
    else:
        nuevo_qr = QREdificio(
            ruta_archivo=ruta_relativa,
            nombre_original=nombre_original,
            subido_por=admin_email,
        )
        db.add(nuevo_qr)
        db.commit()
        db.refresh(nuevo_qr)
        return nuevo_qr


# ─────────────────────────────────────────────────────────────────────────────
# Lógica de elegibilidad de socios (RF09 / RF10)
# ─────────────────────────────────────────────────────────────────────────────

def obtener_socios_elegibles(db: Session) -> tuple[list[dict], list[dict]]:
    """
    Determina qué socios activos pueden recibir el QR por mail y cuáles quedan
    bloqueados por deuda.

    Criterio:
      - Elegible: estado_cuota in ["al_dia", "por_vencer"] → cuota vigente o
        a punto de vencer (dentro de los próximos 7 días).
      - Bloqueado: estado_cuota == "vencido" → cuota vencida o sin pago.

    Returns:
        Tupla (elegibles, bloqueados), ambas listas de dicts con info del socio.
    """
    from app.services.socio_service import obtener_estado_cuotas

    estado_cuotas = obtener_estado_cuotas(db)

    elegibles = []
    bloqueados = []

    for socio in estado_cuotas:
        estado_cuota = socio.get("estado_cuota", "vencido")
        info = {
            "id": socio["id"],
            "nombre": socio["nombre"],
            "apellido": socio["apellido"],
            "email": socio["email"],
            "dni": socio["dni"],
            "estado_cuota": estado_cuota,
        }
        if estado_cuota in ("al_dia", "por_vencer"):
            elegibles.append(info)
        else:
            bloqueados.append(info)

    return elegibles, bloqueados


# ─────────────────────────────────────────────────────────────────────────────
# Envío de correo con QR adjunto (RF09)
# ─────────────────────────────────────────────────────────────────────────────

def enviar_qr_por_mail(
    socio_email: str,
    socio_nombre: str,
    ruta_imagen: str,
) -> bool:
    """
    Envía el correo con el QR de acceso al edificio adjunto.

    Si SMTP_ENABLED es False (por defecto en desarrollo), la función simula
    el envío y retorna True sin abrir ninguna conexión SMTP real.

    Args:
        socio_email: Dirección de correo del socio destinatario.
        socio_nombre: Nombre completo del socio (para personalizar el cuerpo).
        ruta_imagen: Ruta absoluta al archivo de imagen del QR.

    Returns:
        True si el envío fue exitoso (o simulado), False si hubo error.
    """
    settings = get_settings()

    if not settings.SMTP_ENABLED:
        logger.info(
            "SMTP deshabilitado. Simulando envío de QR a %s (%s).",
            socio_nombre,
            socio_email,
        )
        return True

    try:
        msg = MIMEMultipart()
        msg["From"] = settings.SMTP_FROM or settings.SMTP_USER
        msg["To"] = socio_email
        msg["Subject"] = "Tu código QR de acceso al edificio – Gimnasio"

        cuerpo = (
            f"Hola {socio_nombre},\n\n"
            "Te enviamos tu código QR de acceso al edificio actualizado.\n"
            "Por favor, presentalo en la entrada del edificio para poder ingresar.\n\n"
            "Saludos,\nEl equipo del Gimnasio"
        )
        msg.attach(MIMEText(cuerpo, "plain", "utf-8"))

        # Adjuntar imagen QR
        with open(ruta_imagen, "rb") as f:
            adjunto = MIMEBase("application", "octet-stream")
            adjunto.set_payload(f.read())
        encoders.encode_base64(adjunto)
        adjunto.add_header(
            "Content-Disposition",
            f'attachment; filename="{os.path.basename(ruta_imagen)}"',
        )
        msg.attach(adjunto)

        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            server.ehlo()
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.sendmail(msg["From"], socio_email, msg.as_string())

        logger.info("QR enviado exitosamente a %s (%s).", socio_nombre, socio_email)
        return True

    except Exception as exc:
        logger.error(
            "Error al enviar QR a %s (%s): %s", socio_nombre, socio_email, exc
        )
        return False


# ─────────────────────────────────────────────────────────────────────────────
# Orquestación del despacho completo
# ─────────────────────────────────────────────────────────────────────────────

def despachar_qr_a_socios(db: Session) -> dict:
    """
    Orquesta el despacho del QR vigente a todos los socios elegibles.

    Flujo:
      1. Verifica que exista un QR vigente.
      2. Obtiene elegibles y bloqueados.
      3. Envía mail a cada elegible; registra éxitos y errores.
      4. Retorna un dict-reporte con contadores y listas.

    Returns:
        Dict con claves: total_elegibles, enviados, bloqueados,
        socios_bloqueados, socios_enviados, errores.
    """
    qr = obtener_qr_vigente(db)
    if not qr:
        return {
            "total_elegibles": 0,
            "enviados": 0,
            "bloqueados": 0,
            "socios_bloqueados": [],
            "socios_enviados": [],
            "errores": [],
            "detalle": "No hay QR vigente para despachar.",
        }

    settings = get_settings()
    ruta_absoluta = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        qr.ruta_archivo.replace("/", os.sep),
    )

    elegibles, bloqueados = obtener_socios_elegibles(db)

    enviados = []
    errores = []

    for socio in elegibles:
        nombre_completo = f"{socio['nombre']} {socio['apellido']}"
        ok = enviar_qr_por_mail(socio["email"], nombre_completo, ruta_absoluta)
        if ok:
            enviados.append(socio)
        else:
            errores.append({**socio, "motivo": "Error al enviar el correo"})

    return {
        "total_elegibles": len(elegibles),
        "enviados": len(enviados),
        "bloqueados": len(bloqueados),
        "socios_bloqueados": bloqueados,
        "socios_enviados": enviados,
        "errores": errores,
    }
