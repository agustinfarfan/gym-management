import sys
import json
from app.database import SessionLocal
from app.models.rutina import Rutina
from app.schemas.rutina import RutinaResponse
from app.services import rutina_service

db = SessionLocal()
rutinas = rutina_service.obtener_rutinas(db)
print(f"Total rutinas: {len(rutinas)}")

try:
    for r in rutinas:
        # Intenta parsearlo con el esquema
        r_resp = RutinaResponse.model_validate(r)
    print("Serialization OK!")
except Exception as e:
    import traceback
    traceback.print_exc()
finally:
    db.close()
