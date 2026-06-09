from fastapi import APIRouter, File, UploadFile, Depends
from sqlalchemy.orm import Session
from app.utils.dependencies import get_db
from app.services.importacion_service import process_import
# Si hubiera dependencia de auth admin: from app.utils.dependencies import get_current_admin

router = APIRouter(prefix="/importacion", tags=["Importación"])

@router.post("/migrar")
async def migrar_datos(
    file: UploadFile = File(...), 
    db: Session = Depends(get_db)
    # admin = Depends(get_current_admin) # Asumimos que lo protegerías según tu auth
):
    """
    Recibe un archivo Excel (.xls, .xlsx) o CSV con datos a migrar.
    Procesa Socios, Entrenadores, Rutinas y Pagos basados en nombres de hojas o columnas.
    """
    resultado = process_import(file, db)
    return resultado
