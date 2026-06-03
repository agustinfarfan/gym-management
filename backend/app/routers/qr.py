"""
qr.py – Router para el módulo de QR del edificio.

Endpoints:
  GET  /qr/          → Info del QR vigente (sin imagen)
  POST /qr/upload    → Subir nueva imagen QR (reemplaza anterior + despacha mails)
  POST /qr/reenviar  → Reenvía el QR vigente manualmente a socios elegibles
  GET  /qr/preview   → Devuelve la imagen del QR actual como archivo
"""
import os
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.schemas.qr import QREdificioResponse, DespachoResultado
from app.services import qr_service
from app.utils.dependencies import get_db, require_admin_role

router = APIRouter()

ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
MAX_FILE_SIZE_MB = 10

MIME_TYPES = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".gif": "image/gif",
}


@router.get("/", response_model=QREdificioResponse | None)
async def obtener_qr_vigente(
    db: Session = Depends(get_db),
    _current_user=Depends(require_admin_role),
):
    """Retorna la información del QR vigente, o null si no existe."""
    return qr_service.obtener_qr_vigente(db)


@router.post("/upload", response_model=DespachoResultado, status_code=status.HTTP_200_OK)
async def subir_qr(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    _current_user=Depends(require_admin_role),
):
    """
    Sube una nueva imagen de QR del edificio.

    - Reemplaza el QR anterior (no se conserva historial).
    - Automáticamente despacha correos a socios activos con cuota al día.
    - Bloquea el envío a socios con cuota vencida o sin pago.
    """
    # Validar extensión
    _, ext = os.path.splitext(file.filename or "")
    ext = ext.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Formato no permitido. Use: {', '.join(ALLOWED_EXTENSIONS)}",
        )

    # Leer contenido y validar tamaño
    contenido = await file.read()
    if len(contenido) > MAX_FILE_SIZE_MB * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"El archivo supera el límite de {MAX_FILE_SIZE_MB} MB.",
        )
    if len(contenido) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El archivo está vacío.",
        )

    # Guardar en disco y BD
    qr_service.guardar_qr(
        db=db,
        contenido_bytes=contenido,
        nombre_original=file.filename or f"qr{ext}",
        extension=ext,
        admin_email=_current_user.email,
    )

    # Despachar correos automáticamente
    resultado = qr_service.despachar_qr_a_socios(db)

    return DespachoResultado(**resultado)


@router.post("/reenviar", response_model=DespachoResultado, status_code=status.HTTP_200_OK)
async def reenviar_qr(
    db: Session = Depends(get_db),
    _current_user=Depends(require_admin_role),
):
    """
    Reenvía manualmente el QR vigente a todos los socios con cuota al día.
    Útil para reintentos sin necesidad de cargar un nuevo QR.
    """
    qr = qr_service.obtener_qr_vigente(db)
    if not qr:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No hay ningún QR vigente para reenviar. Cargue uno primero.",
        )

    resultado = qr_service.despachar_qr_a_socios(db)
    return DespachoResultado(**resultado)


@router.get("/preview")
async def preview_qr(
    db: Session = Depends(get_db),
    _current_user=Depends(require_admin_role),
):
    """Devuelve la imagen QR vigente como archivo descargable/visualizable."""
    qr = qr_service.obtener_qr_vigente(db)
    if not qr:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No hay ningún QR vigente.",
        )

    ruta_absoluta = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        qr.ruta_archivo.replace("/", os.sep),
    )

    if not os.path.isfile(ruta_absoluta):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El archivo de imagen no fue encontrado en el servidor.",
        )

    _, ext = os.path.splitext(qr.nombre_original or "")
    media_type = MIME_TYPES.get(ext.lower(), "image/png")

    return FileResponse(
        ruta_absoluta,
        media_type=media_type,
        filename=qr.nombre_original,
    )
