import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import logging
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

def send_email(to_email: str, subject: str, body_text: str):
    if not settings.SMTP_ENABLED:
        logger.info(f"[MOCK EMAIL] To: {to_email} | Subject: {subject} | Body:\n{body_text}")
        return

    from_email = settings.SMTP_FROM or settings.SMTP_USER
    msg = MIMEMultipart()
    msg['From'] = from_email
    msg['To'] = to_email
    msg['Subject'] = subject
    msg.attach(MIMEText(body_text, 'plain', 'utf-8'))

    try:
        server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT)
        server.starttls()
        if settings.SMTP_USER and settings.SMTP_PASSWORD:
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        server.send_message(msg)
        server.quit()
        logger.info(f"Email sent successfully to {to_email}")
    except Exception as e:
        logger.error(f"Failed to send email to {to_email}: {e}")


def send_email_html(to_email: str, subject: str, html_body: str):
    """Envía un email con contenido HTML (para rutinas mobile-optimized)."""
    if not settings.SMTP_ENABLED:
        logger.info(f"[MOCK HTML EMAIL] To: {to_email} | Subject: {subject} | HTML Length: {len(html_body)} chars")
        return

    from_email = settings.SMTP_FROM or settings.SMTP_USER
    msg = MIMEMultipart("alternative")
    msg['From'] = from_email
    msg['To'] = to_email
    msg['Subject'] = subject

    # Adjuntar versión HTML
    msg.attach(MIMEText(html_body, 'html', 'utf-8'))

    try:
        server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT)
        server.starttls()
        if settings.SMTP_USER and settings.SMTP_PASSWORD:
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        server.send_message(msg)
        server.quit()
        logger.info(f"HTML email sent successfully to {to_email}")
    except Exception as e:
        logger.error(f"Failed to send HTML email to {to_email}: {e}")
