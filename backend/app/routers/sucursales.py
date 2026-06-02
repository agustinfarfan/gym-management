from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.models.sucursal import Sucursal
from app.schemas.sucursal import SucursalResponse
from app.utils.dependencies import get_db

router = APIRouter()

@router.get("/", response_model=list[SucursalResponse])
async def listar_sucursales(db: Session = Depends(get_db)):
    """Devuelve todas las sucursales activas."""
    return db.query(Sucursal).filter(Sucursal.activo == True).all()
