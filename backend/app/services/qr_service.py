"""
qr_service.py
Servicio para gestión del QR de acceso al edificio por sucursal y despacho de correos.

Responsabilidades:
  1. Mantener un QR vigente por sucursal (upsert por sucursal_id).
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
from app.models.sucursal import Sucursal
from app.models.rutina import Rutina
from app.config import get_settings
import json

logger = logging.getLogger(__name__)

# Directorio de almacenamiento del QR dentro del backend
UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "uploads", "qr")
QR_FILENAME = "sucursal_{sucursal_id}_qr"  # nombre base sin extensión


# ─────────────────────────────────────────────────────────────────────────────
# Consulta y persistencia del QR vigente
# ─────────────────────────────────────────────────────────────────────────────

def obtener_qr_vigente(db: Session, sucursal_id: int) -> Optional[QREdificio]:
    """Retorna el QR vigente de una sucursal específica, o None si no existe."""
    return (
        db.query(QREdificio)
        .filter(QREdificio.sucursal_id == sucursal_id)
        .first()
    )


def obtener_todos_qr_vigentes(db: Session) -> list[QREdificio]:
    """
    Retorna el QR vigente de cada sucursal activa.
    Incluye nombre de sucursal para el frontend.
    """
    sucursales = db.query(Sucursal).filter(Sucursal.activo == True).all()
    result = []
    for sucursal in sucursales:
        qr = obtener_qr_vigente(db, sucursal.id)
        if qr:
            # Enriquecer con nombre de sucursal para facilitar respuesta
            qr.__dict__["sucursal_nombre"] = sucursal.nombre
            result.append(qr)
    return result


def obtener_sucursal_o_404(db: Session, sucursal_id: int) -> Sucursal:
    """Retorna la sucursal o lanza ValueError si no existe."""
    sucursal = db.query(Sucursal).filter(Sucursal.id == sucursal_id).first()
    if not sucursal:
        raise ValueError(f"Sucursal con id {sucursal_id} no encontrada")
    return sucursal


def guardar_qr(
    db: Session,
    contenido_bytes: bytes,
    nombre_original: str,
    extension: str,
    sucursal_id: int,
    admin_email: Optional[str] = None,
) -> QREdificio:
    """
    Persiste el nuevo QR en disco (sobrescribiendo el anterior de esa sucursal)
    y actualiza/crea el registro en la base de datos.

    Args:
        db: Sesión de base de datos.
        contenido_bytes: Contenido binario del archivo de imagen.
        nombre_original: Nombre original del archivo subido por el admin.
        extension: Extensión del archivo (p.ej. '.png').
        sucursal_id: ID de la sucursal a la que pertenece este QR.
        admin_email: Email del administrador que realiza la subida.

    Returns:
        El registro QREdificio actualizado/creado.
    """
    os.makedirs(UPLOAD_DIR, exist_ok=True)

    # Nombre de archivo único por sucursal (sobrescribe el anterior de esa sucursal)
    base_name = QR_FILENAME.format(sucursal_id=sucursal_id)
    filename = f"{base_name}{extension}"
    ruta_completa = os.path.join(UPLOAD_DIR, filename)

    # Escribir a disco
    with open(ruta_completa, "wb") as f:
        f.write(contenido_bytes)

    # Ruta relativa para guardar en BD
    ruta_relativa = os.path.join("uploads", "qr", filename).replace("\\", "/")

    # Upsert por sucursal: si ya existe el registro para esta sucursal lo actualiza
    qr_existente = db.query(QREdificio).filter(
        QREdificio.sucursal_id == sucursal_id
    ).first()

    if qr_existente:
        qr_existente.ruta_archivo = ruta_relativa
        qr_existente.nombre_original = nombre_original
        qr_existente.subido_por = admin_email
        db.commit()
        db.refresh(qr_existente)
        return qr_existente
    else:
        nuevo_qr = QREdificio(
            sucursal_id=sucursal_id,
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

def obtener_socios_elegibles(db: Session, sucursal_id: Optional[int] = None) -> tuple[list[dict], list[dict]]:
    """
    Determina qué socios activos pueden recibir el QR por mail y cuáles quedan
    bloqueados por deuda o inactividad/suspensión, opcionalmente filtrados por sucursal.

    Criterio de elegibilidad:
      - Estado general del socio: debe ser estrictamente "activo".
      - Estado de cuota: debe estar "al_dia" o "por_vencer".

    Criterio de bloqueo (dentro de la sucursal de interés):
      - Si el socio no cumple alguno de los dos criterios anteriores, se considera bloqueado.

    Returns:
        Tupla (elegibles, bloqueados), ambas listas de dicts con info del socio.
    """
    from app.services.socio_service import obtener_estado_cuotas

    estado_cuotas = obtener_estado_cuotas(db)

    elegibles = []
    bloqueados = []

    for socio in estado_cuotas:
        # Filtrar por sucursal si se solicita
        if sucursal_id is not None and socio.get("sucursal_id") != sucursal_id:
            continue

        estado_socio = socio.get("estado_socio", "inactivo")
        estado_cuota = socio.get("estado_cuota", "vencido")

        info = {
            "id": socio["id"],
            "nombre": socio["nombre"],
            "apellido": socio["apellido"],
            "email": socio["email"],
            "dni": socio["dni"],
            "estado_cuota": estado_cuota,
            "estado_socio": estado_socio,
        }

        if estado_socio == "activo" and estado_cuota in ("al_dia", "por_vencer"):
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
    sucursal_nombre: Optional[str] = None,
    rutinas: list[Rutina] = None,
) -> bool:
    """
    Envía el correo con el QR de acceso al edificio adjunto.

    Si SMTP_ENABLED es False (por defecto en desarrollo), la función simula
    el envío y retorna True sin abrir ninguna conexión SMTP real.

    Args:
        socio_email: Dirección de correo del socio destinatario.
        socio_nombre: Nombre completo del socio (para personalizar el cuerpo).
        ruta_imagen: Ruta absoluta al archivo de imagen del QR.
        sucursal_nombre: Nombre de la sucursal (para personalizar el asunto).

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
        sede_str = f" - {sucursal_nombre}" if sucursal_nombre else ""
        msg = MIMEMultipart()
        msg["From"] = settings.SMTP_FROM or settings.SMTP_USER
        msg["To"] = socio_email
        msg["Subject"] = f"Tu código QR de acceso al edificio{sede_str} - Gimnasio"

        rutinas_texto = ""
        if rutinas:
            rutinas_texto += "\n\nTus rutinas activas:\n"
            for r in rutinas:
                rutinas_texto += f"\n- {r.nombre}"
                if r.descripcion:
                    rutinas_texto += f": {r.descripcion}"
                if r.contenido:
                    try:
                        ejercicios = json.loads(r.contenido)
                        if isinstance(ejercicios, list):
                            for ej in ejercicios:
                                rutinas_texto += f"\n  * {ej.get('nombre', 'Ejercicio')}: {ej.get('series', '-')} series x {ej.get('repeticiones', '-')} reps."
                                if ej.get('descanso'):
                                    rutinas_texto += f" (Descanso: {ej.get('descanso')})"
                    except:
                        pass
            rutinas_texto += "\n"

        cuerpo = (
            f"Hola {socio_nombre},\n\n"
            f"Te enviamos tu código QR de acceso al edificio{sede_str} actualizado.\n"
            "Por favor, presentalo en la entrada del edificio para poder ingresar.\n"
            f"{rutinas_texto}\n"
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

        timeout = 10
        if settings.SMTP_PORT == 465:
            with smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT, timeout=timeout) as server:
                if settings.SMTP_USER and settings.SMTP_PASSWORD:
                    server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
                server.sendmail(msg["From"], socio_email, msg.as_string())
        else:
            with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=timeout) as server:
                server.ehlo()
                server.starttls()
                if settings.SMTP_USER and settings.SMTP_PASSWORD:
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

def despachar_qr_a_socios(db: Session, sucursal_id: int, socios_ids: Optional[list[int]] = None) -> dict:
    """
    Orquesta el despacho del QR de una sucursal a todos los socios elegibles.

    Flujo:
      1. Verifica que exista un QR vigente para la sucursal.
      2. Obtiene elegibles y bloqueados.
      3. Envía mail a cada elegible; registra éxitos y errores.
      4. Retorna un dict-reporte con contadores y listas.

    Returns:
        Dict con claves: total_elegibles, enviados, bloqueados,
        socios_bloqueados, socios_enviados, errores.
    """
    qr = obtener_qr_vigente(db, sucursal_id)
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

    # Obtener nombre de la sucursal para personalizar el mail
    sucursal = db.query(Sucursal).filter(Sucursal.id == sucursal_id).first()
    sucursal_nombre = sucursal.nombre if sucursal else None

    ruta_absoluta = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        qr.ruta_archivo.replace("/", os.sep),
    )

    elegibles, bloqueados = obtener_socios_elegibles(db, sucursal_id=sucursal_id)

    if socios_ids is not None:
        elegibles = [s for s in elegibles if s['id'] in socios_ids]

    enviados = []
    errores = []

    for socio in elegibles:
        nombre_completo = f"{socio['nombre']} {socio['apellido']}"
        rutinas = db.query(Rutina).filter(Rutina.socio_id == socio["id"]).all()

        ok = enviar_qr_por_mail(
            socio["email"],
            nombre_completo,
            ruta_absoluta,
            sucursal_nombre=sucursal_nombre,
            rutinas=rutinas
        )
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
