from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.schemas.socio import SocioCreate, SocioUpdate, SocioResponse, SocioEstadoCuotasResponse
from app.services import socio_service
from app.utils.dependencies import get_db, get_current_user

router = APIRouter()


@router.post("/", response_model=SocioResponse, status_code=status.HTTP_201_CREATED)
async def crear_socio(
    socio: SocioCreate,
    db: Session = Depends(get_db),
    _current_user=Depends(get_current_user),
):
    try:
        return socio_service.crear_socio(db, socio)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/", response_model=list[SocioResponse])
async def listar_socios(
    estado: Optional[str] = Query(None, description="Filtrar por estado"),
    sucursal_id: Optional[int] = Query(None, description="Filtrar por sucursal"),
    search: Optional[str] = Query(None, description="Búsqueda por nombre/dni/email"),
    estado_cuenta: Optional[str] = Query(None, description="Filtrar por estado de cuenta"),
    plan_id: Optional[int] = Query(None, description="Filtrar por plan"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    _current_user=Depends(get_current_user),
):
    return socio_service.obtener_socios(db, estado, sucursal_id, search, estado_cuenta, plan_id, skip, limit)


@router.get("/estado-cuotas", response_model=list[SocioEstadoCuotasResponse])
async def estado_cuotas(
    db: Session = Depends(get_db),
    _current_user=Depends(get_current_user),
):
    """
    Retorna el listado de socios activos con su estado de cuota:
    - al_dia: Vencimiento mayor a 7 días
    - por_vencer: Vencimiento dentro de los próximos 7 días
    - vencido: Vencimiento pasado o sin pagos
    """
    return socio_service.obtener_estado_cuotas(db)


@router.get("/{socio_id}", response_model=SocioResponse)
async def detalle_socio(
    socio_id: int,
    db: Session = Depends(get_db),
    _current_user=Depends(get_current_user),
):
    socio = socio_service.obtener_socio(db, socio_id)
    if not socio:
        raise HTTPException(status_code=404, detail="Socio no encontrado")
    return socio


@router.put("/{socio_id}", response_model=SocioResponse)
async def actualizar_socio(
    socio_id: int,
    data: SocioUpdate,
    db: Session = Depends(get_db),
    _current_user=Depends(get_current_user),
):
    try:
        socio = socio_service.actualizar_socio(db, socio_id, data)
        if not socio:
            raise HTTPException(status_code=404, detail="Socio no encontrado")
        return socio
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete("/{socio_id}", response_model=SocioResponse)
async def baja_socio(
    socio_id: int,
    db: Session = Depends(get_db),
    _current_user=Depends(get_current_user),
):
    socio = socio_service.baja_socio(db, socio_id)
    if not socio:
        raise HTTPException(status_code=404, detail="Socio no encontrado")
    return socio
