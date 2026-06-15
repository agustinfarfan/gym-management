from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import Optional

from app.schemas.rutina import RutinaCreate, RutinaUpdate, RutinaResponse, AsignarRutinaRequest
from app.services import rutina_service, socio_service
from app.utils.dependencies import get_db, get_current_user
from pydantic import BaseModel

class EnviarRutinasPayload(BaseModel):
    socios_ids: Optional[list[int]] = None

router = APIRouter()


@router.post("/", response_model=RutinaResponse, status_code=status.HTTP_201_CREATED)
async def asignar_rutina(
    rutina: RutinaCreate,
    db: Session = Depends(get_db),
    _current_user=Depends(get_current_user),
):
    if _current_user.rol == "entrenador":
        socio = socio_service.obtener_socio(db, rutina.socio_id)
        # if socio and socio.profesor_id != _current_user.id:
        #     raise HTTPException(status_code=403, detail="No tienes permiso para modificar las rutinas de este socio.")
    
    return rutina_service.crear_rutina(db, rutina)


@router.get("/plantillas", response_model=list[RutinaResponse])
async def obtener_plantillas(
    db: Session = Depends(get_db),
    _current_user=Depends(get_current_user),
):
    # Retornamos solo las plantillas (rutinas sin socio asignado)
    return rutina_service.obtener_plantillas(db)


@router.get("/socio/{socio_id}", response_model=list[RutinaResponse])
async def rutinas_por_socio(
    socio_id: int,
    db: Session = Depends(get_db),
    _current_user=Depends(get_current_user),
):
    return rutina_service.obtener_rutinas_por_socio(db, socio_id)


@router.put("/{rutina_id}", response_model=RutinaResponse)
async def actualizar_rutina(
    rutina_id: int,
    data: RutinaUpdate,
    db: Session = Depends(get_db),
    _current_user=Depends(get_current_user),
):
    rutina = rutina_service.obtener_rutina(db, rutina_id)
    if not rutina:
        raise HTTPException(status_code=404, detail="Rutina no encontrada")
        
    if _current_user.rol == "entrenador":
        socio = socio_service.obtener_socio(db, rutina.socio_id)
        # if socio and socio.profesor_id != _current_user.id:
        #    raise HTTPException(status_code=403, detail="No tienes permiso para modificar las rutinas de este socio.")
            
    rutina_updated = rutina_service.actualizar_rutina(db, rutina_id, data)
    return rutina_updated


@router.delete("/{rutina_id}", status_code=status.HTTP_204_NO_CONTENT)
async def eliminar_rutina(
    rutina_id: int,
    db: Session = Depends(get_db),
    _current_user=Depends(get_current_user),
):
    rutina = rutina_service.obtener_rutina(db, rutina_id)
    if not rutina:
        raise HTTPException(status_code=404, detail="Rutina no encontrada")
        
    if _current_user.rol == "entrenador":
        socio = socio_service.obtener_socio(db, rutina.socio_id)
        # if socio and socio.profesor_id != _current_user.id:
        #    raise HTTPException(status_code=403, detail="No tienes permiso para modificar las rutinas de este socio.")
            
    success = rutina_service.eliminar_rutina(db, rutina_id)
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
        if _current_user.rol == "entrenador":
            socio = socio_service.obtener_socio(db, s_id)
            # if socio and socio.profesor_id != _current_user.id:
            #     raise HTTPException(status_code=403, detail="No tienes permiso para asignar rutinas a uno de los socios seleccionados.")
                
        nueva_rutina_data = RutinaCreate(
            socio_id=s_id,
            entrenador_id=plantilla.entrenador_id,
            nombre=plantilla.nombre,
            descripcion=plantilla.descripcion,
            contenido=plantilla.contenido
        )
        rutina_service.crear_rutina(db, nueva_rutina_data)
    return {"message": f"Rutina asignada a {len(data.socios_ids)} socios"}

@router.post("/despachar", status_code=status.HTTP_200_OK)
async def despachar_rutinas(
    payload: EnviarRutinasPayload,
    db: Session = Depends(get_db),
    _current_user=Depends(get_current_user),
):
    resultado = rutina_service.despachar_rutinas_por_mail(db, payload.socios_ids)
    return resultado
