import os
import sys

# Asegurar que el backend está en el path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import text
from app.database import engine

def migrate():
    with engine.begin() as conn:
        try:
            print("Ejecutando ALTER TABLE...")
            # En SQL Server, se usa ADD columna tipo
            conn.execute(text("ALTER TABLE clases ADD dias VARCHAR(150) NULL;"))
            print("Columna 'dias' agregada.")
        except Exception as e:
            print(f"Nota: 'dias' error o ya existe. {e}")

        try:
            conn.execute(text("ALTER TABLE clases ADD horarios VARCHAR(150) NULL;"))
            print("Columna 'horarios' agregada.")
        except Exception as e:
            print(f"Nota: 'horarios' error o ya existe. {e}")

        try:
            conn.execute(text("ALTER TABLE clases ADD sucursal_id INT NULL;"))
            conn.execute(text("ALTER TABLE clases ADD CONSTRAINT fk_clases_sucursal FOREIGN KEY (sucursal_id) REFERENCES sucursales(id);"))
            print("Columna 'sucursal_id' agregada y FK configurada.")
        except Exception as e:
            print(f"Nota: 'sucursal_id' error o ya existe. {e}")

if __name__ == "__main__":
    migrate()
    print("Migración completada.")
