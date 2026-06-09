import sys
import os
sys.path.append(os.getcwd())
from app.database import Base, engine
from app.models import socio, pago, admin, entrenador, rutina, plan, sucursal, historial_socio, historial_cuenta, qr_edificio

for table_name, table in Base.metadata.tables.items():
    print(f'Table: {table_name}')
    for column in table.columns:
        print(f'  - {column.name} ({column.type})')
