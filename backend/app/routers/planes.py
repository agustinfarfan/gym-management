from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.models.plan import Plan
from app.schemas.plan import PlanCreate, PlanUpdate, PlanResponse
from app.utils.dependencies import get_db, get_current_user, require_admin_role

router = APIRouter()

@router.post("/", response_model=PlanResponse, status_code=status.HTTP_201_CREATED)
async def crear_plan(
    plan_data: PlanCreate,
    db: Session = Depends(get_db),
    _current_user=Depends(require_admin_role)
):
    plan = Plan(**plan_data.model_dump())
    db.add(plan)
    db.commit()
    db.refresh(plan)
    return plan

@router.get("/", response_model=List[PlanResponse])
async def obtener_planes(
    estado: str = None,
    db: Session = Depends(get_db),
    _current_user=Depends(get_current_user)
):
    query = db.query(Plan)
    if estado:
        query = query.filter(Plan.estado == estado)
    return query.all()

@router.put("/{plan_id}", response_model=PlanResponse)
async def actualizar_plan(
    plan_id: int,
    data: PlanUpdate,
    db: Session = Depends(get_db),
    _current_user=Depends(require_admin_role)
):
    plan = db.query(Plan).filter(Plan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan no encontrado")
    
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(plan, k, v)
    
    db.commit()
    db.refresh(plan)
    return plan

@router.delete("/{plan_id}")
async def eliminar_plan(
    plan_id: int,
    db: Session = Depends(get_db),
    _current_user=Depends(require_admin_role)
):
    plan = db.query(Plan).filter(Plan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan no encontrado")
    db.delete(plan)
    db.commit()
    return {"message": "Plan eliminado correctamente"}
