import sqlalchemy as sa
from app.database import engine, SessionLocal
from app.models.sucursal import Sucursal

def main():
    print("Conectando a la base de datos...")
    
    with engine.connect() as conn:
        print("Alterando tabla administradores (legajo)...")
        try:
            conn.execute(sa.text("ALTER TABLE administradores ADD legajo VARCHAR(50);"))
            conn.commit()
            print("Columna legajo agregada con éxito.")
        except Exception as e:
            print(f"La columna legajo ya existe o no se pudo agregar: {e}")

        print("Alterando tabla administradores (especialidades)...")
        try:
            conn.execute(sa.text("ALTER TABLE administradores ADD especialidades VARCHAR(255);"))
            conn.commit()
            print("Columna especialidades agregada con éxito.")
        except Exception as e:
            print(f"La columna especialidades ya existe o no se pudo agregar: {e}")
            
    print("Verificando sucursales...")
    db = SessionLocal()
    try:
        if db.query(Sucursal).count() == 0:
            print("No se encontraron sucursales. Creando 'Sede Central'...")
            s = Sucursal(nombre="Sede Central", direccion="Calle Falsa 123", telefono="123456789")
            db.add(s)
            db.commit()
            print("Sucursal 'Sede Central' creada con éxito.")
    except Exception as e:
        print(f"Error al verificar sucursales: {e}")
    finally:
        db.close()

    print("Actualización de base de datos completada.")

if __name__ == "__main__":
    main()
