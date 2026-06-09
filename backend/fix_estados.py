from app.database import SessionLocal
from app.services.socio_service import sincronizar_estados_y_notificar
from app.models.socio import Socio

def fix():
    db = SessionLocal()
    try:
        # Reemplazar manualmente los "Pagó" por "Al Día" o reevaluar todos
        socios = db.query(Socio).filter(Socio.estado_cuenta == 'Pagó').all()
        for s in socios:
            s.estado_cuenta = 'Al día'
        db.commit()
        
        print(f"Reemplazados {len(socios)} socios con estado 'Pagó'.")
        
        print("Ejecutando sincronizar_estados_y_notificar...")
        sincronizar_estados_y_notificar(db)
        print("Sincronización completada.")
    finally:
        db.close()

if __name__ == "__main__":
    fix()
