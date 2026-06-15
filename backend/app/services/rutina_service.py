from sqlalchemy.orm import Session
from typing import Optional
import json
import logging
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from app.models.rutina import Rutina
from app.models.socio import Socio
from app.schemas.rutina import RutinaCreate, RutinaUpdate
from app.utils.email import send_email_html
from app.config import get_settings

logger = logging.getLogger(__name__)


def crear_rutina(db: Session, rutina_data: RutinaCreate) -> Rutina:
    rutina = Rutina(**rutina_data.model_dump())
    db.add(rutina)
    db.commit()
    db.refresh(rutina)

    # RF13: Si la rutina está asignada a un socio, enviar email automáticamente
    if rutina.socio_id:
        _enviar_rutina_email(db, rutina)

    return rutina


def obtener_plantillas(db: Session) -> list[Rutina]:
    return db.query(Rutina).filter(Rutina.socio_id.is_(None)).order_by(Rutina.id.desc()).all()


def obtener_rutinas(db: Session) -> list[Rutina]:
    """Retorna todas las rutinas (plantillas + asignadas)."""
    return db.query(Rutina).order_by(Rutina.id.desc()).all()


def obtener_rutinas_por_socio(
    db: Session, socio_id: int
) -> list[Rutina]:
    query = db.query(Rutina).filter(Rutina.socio_id == socio_id)
    return query.order_by(Rutina.id.desc()).all()


def obtener_rutina(db: Session, rutina_id: int) -> Rutina | None:
    return db.query(Rutina).filter(Rutina.id == rutina_id).first()


def actualizar_rutina(
    db: Session, rutina_id: int, data: RutinaUpdate
) -> Rutina | None:
    rutina = db.query(Rutina).filter(Rutina.id == rutina_id).first()
    if not rutina:
        return None
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(rutina, key, value)
    db.commit()
    db.refresh(rutina)

    # RF13: Si la rutina está asignada a un socio, enviar email automáticamente
    if rutina.socio_id:
        _enviar_rutina_email(db, rutina)

    return rutina


def eliminar_rutina(db: Session, rutina_id: int) -> bool:
    rutina = db.query(Rutina).filter(Rutina.id == rutina_id).first()
    if not rutina:
        return False
    db.delete(rutina)
    db.commit()
    return True


def enviar_rutina_email_manual(db: Session, rutina_id: int) -> bool:
    """Reenvío manual del email de rutina."""
    rutina = db.query(Rutina).filter(Rutina.id == rutina_id).first()
    if not rutina or not rutina.socio_id:
        return False
    return _enviar_rutina_email(db, rutina)


# ── Helpers privados ─────────────────────────────────────────────────────


def _enviar_rutina_email(db: Session, rutina: Rutina) -> bool:
    """Genera el HTML mobile-optimized y envía el email al socio."""
    socio = db.query(Socio).filter(Socio.id == rutina.socio_id).first()
    if not socio or not socio.email:
        logger.warning(f"No se pudo enviar email de rutina #{rutina.id}: socio sin email")
        return False

    # Parsear ejercicios del JSON
    ejercicios = []
    if rutina.contenido:
        try:
            ejercicios = json.loads(rutina.contenido)
        except (json.JSONDecodeError, TypeError):
            # Si no es JSON válido, tratamos el contenido como texto plano
            ejercicios = []

    # Obtener nombre del entrenador
    entrenador_nombre = "El equipo del gimnasio"
    if rutina.entrenador_id and rutina.entrenador:
        entrenador_nombre = f"{rutina.entrenador.nombre} {rutina.entrenador.apellido}"

    html = _generar_html_rutina(
        socio_nombre=f"{socio.nombre} {socio.apellido}",
        rutina_nombre=rutina.nombre,
        rutina_descripcion=rutina.descripcion,
        ejercicios=ejercicios,
        contenido_texto=rutina.contenido if not ejercicios else None,
        entrenador_nombre=entrenador_nombre,
    )

    asunto = f"Tu Rutina de Entrenamiento: {rutina.nombre}"
    send_email_html(socio.email, asunto, html)
    logger.info(f"Email de rutina '{rutina.nombre}' enviado a {socio.email}")
    return True


def _generar_html_rutina(
    socio_nombre: str,
    rutina_nombre: str,
    rutina_descripcion: str | None,
    ejercicios: list[dict],
    contenido_texto: str | None,
    entrenador_nombre: str,
) -> str:
    """Genera un HTML responsive mobile-first para la rutina."""

    # Generar filas de ejercicios
    filas_html = ""
    if ejercicios:
        for i, ej in enumerate(ejercicios, 1):
            obs = ej.get("observaciones", "")
            obs_html = f'<div style="font-size:11px;color:#94a3b8;margin-top:2px;">{obs}</div>' if obs else ""
            filas_html += f"""
            <tr style="border-bottom:1px solid #334155;">
                <td style="padding:10px 8px;color:#e2e8f0;font-weight:600;font-size:14px;">
                    {ej.get("nombre", f"Ejercicio {i}")}
                    {obs_html}
                </td>
                <td style="padding:10px 8px;text-align:center;color:#38bdf8;font-weight:700;font-size:14px;">
                    {ej.get("series", "-")}
                </td>
                <td style="padding:10px 8px;text-align:center;color:#a78bfa;font-weight:700;font-size:14px;">
                    {ej.get("repeticiones", "-")}
                </td>
                <td style="padding:10px 8px;text-align:center;color:#fbbf24;font-size:13px;">
                    {ej.get("descanso", "-")}s
                </td>
            </tr>"""

    # Sección de ejercicios o texto plano
    if filas_html:
        contenido_section = f"""
        <table width="100%" cellpadding="0" cellspacing="0" style="border-collapse:collapse;margin-top:16px;">
            <thead>
                <tr style="background:#1e293b;border-bottom:2px solid #6366f1;">
                    <th style="padding:10px 8px;text-align:left;color:#94a3b8;font-size:11px;text-transform:uppercase;letter-spacing:1px;">Ejercicio</th>
                    <th style="padding:10px 8px;text-align:center;color:#94a3b8;font-size:11px;text-transform:uppercase;letter-spacing:1px;">Series</th>
                    <th style="padding:10px 8px;text-align:center;color:#94a3b8;font-size:11px;text-transform:uppercase;letter-spacing:1px;">Reps</th>
                    <th style="padding:10px 8px;text-align:center;color:#94a3b8;font-size:11px;text-transform:uppercase;letter-spacing:1px;">Descanso</th>
                </tr>
            </thead>
            <tbody>
                {filas_html}
            </tbody>
        </table>"""
    elif contenido_texto:
        contenido_section = f"""
        <div style="background:#1e293b;border-radius:8px;padding:16px;margin-top:16px;color:#e2e8f0;font-size:14px;white-space:pre-wrap;font-family:monospace;">
            {contenido_texto}
        </div>"""
    else:
        contenido_section = '<p style="color:#94a3b8;margin-top:16px;">No hay ejercicios definidos en esta rutina.</p>'



    # Descripción
    desc_html = ""
    if rutina_descripcion:
        desc_html = f'<p style="color:#cbd5e1;font-size:14px;margin:12px 0 0 0;line-height:1.5;">{rutina_descripcion}</p>'

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{rutina_nombre}</title>
</head>
<body style="margin:0;padding:0;background-color:#0f172a;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;">
    <table width="100%" cellpadding="0" cellspacing="0" style="background:#0f172a;">
        <tr>
            <td align="center" style="padding:20px 12px;">
                <table width="100%" cellpadding="0" cellspacing="0" style="max-width:600px;background:#1e293b;border-radius:16px;overflow:hidden;border:1px solid #334155;">
                    
                    <!-- Header -->
                    <tr>
                        <td style="background:linear-gradient(135deg,#6366f1,#8b5cf6);padding:24px 20px;">
                            <h1 style="margin:0;color:#ffffff;font-size:22px;font-weight:700;">🏋️ Tu Rutina de Entrenamiento</h1>
                            <p style="margin:6px 0 0 0;color:rgba(255,255,255,0.85);font-size:14px;">Preparada especialmente para vos</p>
                        </td>
                    </tr>

                    <!-- Body -->
                    <tr>
                        <td style="padding:24px 20px;">
                            <!-- Saludo -->
                            <p style="color:#e2e8f0;font-size:16px;margin:0 0 16px 0;">
                                Hola <strong>{socio_nombre}</strong>,
                            </p>
                            <p style="color:#94a3b8;font-size:14px;margin:0 0 20px 0;line-height:1.5;">
                                Tu entrenador <strong style="color:#a78bfa;">{entrenador_nombre}</strong> te ha preparado la siguiente rutina:
                            </p>

                            <!-- Nombre de la rutina -->
                            <div style="background:#0f172a;border-radius:10px;padding:16px;border-left:4px solid #6366f1;">
                                <h2 style="margin:0;color:#f1f5f9;font-size:18px;">📋 {rutina_nombre}</h2>
                                {desc_html}
                            </div>

                            <!-- Ejercicios -->
                            {contenido_section}

                            <!-- CTA -->
                            <div style="margin-top:24px;padding:16px;background:#0f172a;border-radius:10px;text-align:center;">
                                <p style="color:#94a3b8;font-size:13px;margin:0;">
                                    💪 ¡Dale con todo! Recordá mantener buena técnica y respetar los descansos.
                                </p>
                            </div>
                        </td>
                    </tr>

                    <!-- Footer -->
                    <tr>
                        <td style="padding:16px 20px;background:#0f172a;border-top:1px solid #334155;text-align:center;">
                            <p style="color:#475569;font-size:12px;margin:0;">
                                Este email fue enviado automáticamente por GymManager.
                            </p>
                        </td>
                    </tr>
                </table>
            </td>
        </tr>
    </table>
</body>
</html>"""

def enviar_rutinas_mail(socio_email: str, socio_nombre: str, rutinas: list) -> bool:
    settings = get_settings()

    if not settings.SMTP_ENABLED:
        logger.info("SMTP deshabilitado. Simulando envío de Rutinas a %s (%s).", socio_nombre, socio_email)
        return True

    try:
        msg = MIMEMultipart()
        msg["From"] = settings.SMTP_FROM or settings.SMTP_USER
        msg["To"] = socio_email
        msg["Subject"] = "Tus Rutinas Actualizadas - Gimnasio"

        rutinas_texto = ""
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
            f"Te enviamos el detalle de tus rutinas activas asignadas:\n"
            f"{rutinas_texto}\n"
            "Saludos,\nEl equipo del Gimnasio"
        )
        msg.attach(MIMEText(cuerpo, "plain", "utf-8"))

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

        return True
    except Exception as exc:
        logger.error("Error al enviar rutinas a %s (%s): %s", socio_nombre, socio_email, exc)
def despachar_rutinas_por_mail(db: Session, socios_ids: list[int] = None) -> dict:
    from app.models.socio import Socio
    from sqlalchemy import func
    query = db.query(Socio).filter(func.lower(Socio.estado) == "activo")
    if socios_ids is not None and len(socios_ids) > 0:
        query = query.filter(Socio.id.in_(socios_ids))

    socios = query.all()

    enviados = 0
    errores = []

    for socio in socios:
        rutinas = db.query(Rutina).filter(Rutina.socio_id == socio.id).all()
        if not rutinas:
            if socios_ids is not None and len(socios_ids) > 0:
                errores.append({"id": socio.id, "nombre": socio.nombre, "apellido": socio.apellido})
            continue
            
        nombre_completo = f"{socio.nombre} {socio.apellido}"
        ok = enviar_rutinas_mail(socio.email, nombre_completo, rutinas)
        
        if ok:
            enviados += 1
        else:
            errores.append({"id": socio.id, "nombre": socio.nombre, "apellido": socio.apellido})
            
    return {"enviados": enviados, "errores": len(errores)}
