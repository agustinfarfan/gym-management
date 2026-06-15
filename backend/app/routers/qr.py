"""
qr.py – Router para el módulo de QR del edificio por sucursal.

Endpoints:
  GET  /qr/                          → Lista de QRs vigentes (uno por sucursal con QR activo)
  GET  /qr/{sucursal_id}             → QR vigente de una sucursal específica
  POST /qr/{sucursal_id}/upload      → Sube nueva imagen QR para una sucursal
  POST /qr/{sucursal_id}/reenviar    → Reenvía el QR vigente de una sucursal
  GET  /qr/{sucursal_id}/preview     → Imagen del QR de una sucursal como archivo
"""
import os
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel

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

class ReenviarPayload(BaseModel):
    socios_ids: Optional[list[int]] = None


# ── helpers internos ──────────────────────────────────────────────────────────

def _validar_archivo(file: UploadFile, contenido: bytes) -> str:
    """Valida extensión y tamaño del archivo. Retorna la extensión."""
    _, ext = os.path.splitext(file.filename or "")
    ext = ext.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Formato no permitido. Use: {', '.join(ALLOWED_EXTENSIONS)}",
        )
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
    return ext


def _enriquecer_con_sucursal(qr) -> dict:
    """Añade sucursal_nombre al dict del QR si tiene relación cargada."""
    data = {c.name: getattr(qr, c.name) for c in qr.__table__.columns}
    # sucursal_nombre puede haber sido inyectado en __dict__ por el servicio
    data["sucursal_nombre"] = getattr(qr, "sucursal_nombre", None) or (
        qr.sucursal.nombre if qr.sucursal else None
    )
    return data


# ── endpoints ─────────────────────────────────────────────────────────────────

@router.get("/", response_model=List[QREdificioResponse])
async def listar_qrs_vigentes(
    db: Session = Depends(get_db),
    _current_user=Depends(require_admin_role),
):
    """Retorna la lista de QRs vigentes, uno por cada sucursal que tenga uno cargado."""
    qrs = qr_service.obtener_todos_qr_vigentes(db)
    return [_enriquecer_con_sucursal(q) for q in qrs]


@router.get("/{sucursal_id}", response_model=QREdificioResponse | None)
async def obtener_qr_de_sucursal(
    sucursal_id: int,
    db: Session = Depends(get_db),
    _current_user=Depends(require_admin_role),
):
    """Retorna el QR vigente de una sucursal específica, o null si no tiene."""
    qr = qr_service.obtener_qr_vigente(db, sucursal_id)
    if not qr:
        return None
    sucursal = qr.sucursal
    qr.__dict__["sucursal_nombre"] = sucursal.nombre if sucursal else None
    return _enriquecer_con_sucursal(qr)


@router.post(
    "/{sucursal_id}/upload",
    response_model=DespachoResultado,
    status_code=status.HTTP_200_OK,
)
async def subir_qr(
    sucursal_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    _current_user=Depends(require_admin_role),
):
    """
    Sube una nueva imagen de QR para la sucursal indicada.

    - Verifica que la sucursal exista.
    - Reemplaza el QR anterior de esa sucursal.
    - Automáticamente despacha correos a socios activos con cuota al día.
    """
    # Verificar que la sucursal existe
    try:
        qr_service.obtener_sucursal_o_404(db, sucursal_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    contenido = await file.read()
    ext = _validar_archivo(file, contenido)

    qr_service.guardar_qr(
        db=db,
        contenido_bytes=contenido,
        nombre_original=file.filename or f"qr{ext}",
        extension=ext,
        sucursal_id=sucursal_id,
        admin_email=_current_user.email,
    )

    resultado = qr_service.despachar_qr_a_socios(db, sucursal_id)
    return DespachoResultado(**resultado)


@router.post(
    "/{sucursal_id}/reenviar",
    response_model=DespachoResultado,
    status_code=status.HTTP_200_OK,
)
async def reenviar_qr(
    sucursal_id: int,
    payload: Optional[ReenviarPayload] = None,
    db: Session = Depends(get_db),
    _current_user=Depends(require_admin_role),
):
    """
    Reenvía manualmente el QR vigente de una sucursal a todos los socios elegibles.
    """
    qr = qr_service.obtener_qr_vigente(db, sucursal_id)
    if not qr:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No hay ningún QR vigente para esta sucursal. Cargue uno primero.",
        )

    socios_ids = payload.socios_ids if payload else None
    resultado = qr_service.despachar_qr_a_socios(db, sucursal_id, socios_ids)
    return DespachoResultado(**resultado)


@router.get("/{sucursal_id}/preview")
async def preview_qr(
    sucursal_id: int,
    db: Session = Depends(get_db),
    _current_user=Depends(require_admin_role),
):
    """Devuelve la imagen QR vigente de la sucursal como archivo descargable/visualizable."""
    qr = qr_service.obtener_qr_vigente(db, sucursal_id)
    if not qr:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No hay ningún QR vigente para esta sucursal.",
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
