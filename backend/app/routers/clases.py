from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.utils.dependencies import get_db
from app.models.clase import Clase
from app.models.socio_clase import SocioClase
from app.models.socio import Socio
from app.models.admin import Administrador
from app.schemas.clase import ClaseCreate, ClaseUpdate, ClaseResponse
from app.schemas.socio import SocioResponse

router = APIRouter()

@router.get("/", response_model=List[ClaseResponse])
def get_clases(
    profesor_id: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(Clase)
    if profesor_id:
        query = query.filter(Clase.profesor_id == profesor_id)
    clases = query.all()
    # Calcular inscriptos para cada clase
    for clase in clases:
        clase.inscriptos_count = len(clase.socios)
        clase.sucursal_nombre = clase.sucursal.nombre if clase.sucursal else None
    return clases


@router.post("/", response_model=ClaseResponse, status_code=status.HTTP_201_CREATED)
def create_clase(clase_data: ClaseCreate, db: Session = Depends(get_db)):
    profesor = db.query(Administrador).filter(Administrador.id == clase_data.profesor_id).first()
    if not profesor:
        raise HTTPException(status_code=404, detail="Profesor no encontrado")

    if profesor.sucursal_id:
        clase_data.sucursal_id = profesor.sucursal_id

    nueva_clase = Clase(**clase_data.model_dump())
    db.add(nueva_clase)
    db.commit()
    db.refresh(nueva_clase)
    nueva_clase.inscriptos_count = 0
    nueva_clase.sucursal_nombre = nueva_clase.sucursal.nombre if nueva_clase.sucursal else None
    return nueva_clase


@router.put("/{clase_id}", response_model=ClaseResponse)
def update_clase(clase_id: int, clase_data: ClaseUpdate, db: Session = Depends(get_db)):
    clase = db.query(Clase).filter(Clase.id == clase_id).first()
    if not clase:
        raise HTTPException(status_code=404, detail="Clase no encontrada")
        
    if clase_data.profesor_id is not None:
        profesor = db.query(Administrador).filter(Administrador.id == clase_data.profesor_id).first()
        if not profesor:
            raise HTTPException(status_code=404, detail="Profesor no encontrado")
        if profesor.sucursal_id:
            clase_data.sucursal_id = profesor.sucursal_id
    else:
        if clase.profesor and clase.profesor.sucursal_id:
            clase_data.sucursal_id = clase.profesor.sucursal_id

    update_data = clase_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(clase, key, value)
        
    db.commit()
    db.refresh(clase)
    clase.inscriptos_count = len(clase.socios)
    clase.sucursal_nombre = clase.sucursal.nombre if clase.sucursal else None
    return clase


@router.delete("/{clase_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_clase(clase_id: int, db: Session = Depends(get_db)):
    clase = db.query(Clase).filter(Clase.id == clase_id).first()
    if not clase:
        raise HTTPException(status_code=404, detail="Clase no encontrada")
    
    db.delete(clase)
    db.commit()
    return None


@router.get("/{clase_id}/socios", response_model=List[SocioResponse])
def get_socios_clase(clase_id: int, db: Session = Depends(get_db)):
    clase = db.query(Clase).filter(Clase.id == clase_id).first()
    if not clase:
        raise HTTPException(status_code=404, detail="Clase no encontrada")
    
    # Return socios that are enrolled
    return clase.socios


@router.post("/{clase_id}/socios/{socio_id}")
def inscribir_socio(clase_id: int, socio_id: int, db: Session = Depends(get_db)):
    clase = db.query(Clase).filter(Clase.id == clase_id).first()
    if not clase:
        raise HTTPException(status_code=404, detail="Clase no encontrada")
        
    socio = db.query(Socio).filter(Socio.id == socio_id).first()
    if not socio:
        raise HTTPException(status_code=404, detail="Socio no encontrado")
        
    inscriptos = db.query(SocioClase).filter(SocioClase.clase_id == clase_id).count()
    if inscriptos >= clase.cupo_maximo:
        raise HTTPException(status_code=400, detail="La clase ya no tiene cupo disponible")
        
    existente = db.query(SocioClase).filter(SocioClase.clase_id == clase_id, SocioClase.socio_id == socio_id).first()
    if existente:
        raise HTTPException(status_code=400, detail="El socio ya está inscripto en esta clase")
        
    nuevo_registro = SocioClase(socio_id=socio_id, clase_id=clase_id)
    db.add(nuevo_registro)
    db.commit()
    return {"detail": "Socio inscripto exitosamente"}


@router.delete("/{clase_id}/socios/{socio_id}")
def dar_baja_socio(clase_id: int, socio_id: int, db: Session = Depends(get_db)):
    existente = db.query(SocioClase).filter(SocioClase.clase_id == clase_id, SocioClase.socio_id == socio_id).first()
    if not existente:
        raise HTTPException(status_code=404, detail="El socio no está inscripto en esta clase")
        
    db.delete(existente)
    db.commit()
    return {"detail": "Socio dado de baja de la clase exitosamente"}
