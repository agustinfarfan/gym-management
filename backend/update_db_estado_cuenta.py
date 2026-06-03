import sqlalchemy as sa
from app.database import engine

def main():
    print("Conectando a la base de datos...")
    
    with engine.connect() as conn:
        print("Alterando tabla socios para agregar estado_cuenta...")
        try:
            # Add column with default value 'Pagó'
            conn.execute(sa.text("ALTER TABLE socios ADD estado_cuenta VARCHAR(20) DEFAULT 'Pagó';"))
            conn.commit()
            print("Columna estado_cuenta agregada con éxito.")
        except Exception as e:
            print(f"La columna estado_cuenta ya existe o no se pudo agregar: {e}")
            
    print("Creando tabla historial_estado_cuenta (será creada automáticamente por SQLAlchemy)...")
    
    # We will import the models and run create_all
    from app.database import Base
    from app.models.socio import Socio
    from app.models.historial_cuenta import HistorialEstadoCuenta
    
    Base.metadata.create_all(bind=engine)
    print("Actualización de base de datos completada.")

if __name__ == "__main__":
    main()
