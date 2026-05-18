from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import Optional

from app.schemas.rutina import RutinaCreate, RutinaUpdate, RutinaResponse, AsignarRutinaRequest
from app.services import rutina_service
from app.utils.dependencies import get_db, get_current_user

router = APIRouter()


@router.post("/", response_model=RutinaResponse, status_code=status.HTTP_201_CREATED)
async def asignar_rutina(
    rutina: RutinaCreate,
    db: Session = Depends(get_db),
    _current_user=Depends(get_current_user),
):
    return rutina_service.crear_rutina(db, rutina)


@router.get("/plantillas", response_model=list[RutinaResponse])
async def obtener_plantillas(
    db: Session = Depends(get_db),
    _current_user=Depends(get_current_user),
):
    return rutina_service.obtener_plantillas(db)


@router.get("/socio/{socio_id}", response_model=list[RutinaResponse])
async def rutinas_por_socio(
    socio_id: int,
    estado: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    _current_user=Depends(get_current_user),
):
    return rutina_service.obtener_rutinas_por_socio(db, socio_id, estado)


@router.put("/{rutina_id}", response_model=RutinaResponse)
async def actualizar_rutina(
    rutina_id: int,
    data: RutinaUpdate,
    db: Session = Depends(get_db),
    _current_user=Depends(get_current_user),
):
    rutina = rutina_service.actualizar_rutina(db, rutina_id, data)
    if not rutina:
        raise HTTPException(status_code=404, detail="Rutina no encontrada")
    return rutina


@router.delete("/{rutina_id}", status_code=status.HTTP_204_NO_CONTENT)
async def eliminar_rutina(
    rutina_id: int,
    db: Session = Depends(get_db),
    _current_user=Depends(get_current_user),
):
    success = rutina_service.eliminar_rutina(db, rutina_id)
    if not success:
        raise HTTPException(status_code=404, detail="Rutina no encontrada")
    return None


@router.post("/{rutina_id}/asignar", status_code=status.HTTP_201_CREATED)
async def asignar_rutina_multiples(
    rutina_id: int,
    data: AsignarRutinaRequest,
    db: Session = Depends(get_db),
    _current_user=Depends(get_current_user),
):
    plantilla = rutina_service.obtener_rutina(db, rutina_id)
    if not plantilla:
        raise HTTPException(status_code=404, detail="Rutina plantilla no encontrada")
    
    for s_id in data.socios_ids:
        nueva_rutina_data = RutinaCreate(
            socio_id=s_id,
            entrenador_id=plantilla.entrenador_id,
            nombre=plantilla.nombre,
            descripcion=plantilla.descripcion,
            fecha_inicio=plantilla.fecha_inicio,
            fecha_fin=plantilla.fecha_fin,
            contenido=plantilla.contenido
        )
        rutina_service.crear_rutina(db, nueva_rutina_data)
    return {"message": f"Rutina asignada a {len(data.socios_ids)} socios"}
