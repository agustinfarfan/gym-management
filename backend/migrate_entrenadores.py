import os
import sys

# Add the backend directory to sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import text
from app.database import engine, Base
from app.models import *  # Ensure all models are loaded

def migrate():
    print("Creando tablas nuevas (entrenadores)...")
    Base.metadata.create_all(bind=engine)
    
    print("Migrando datos...")
    with engine.connect() as conn:
        with conn.begin():
            # Drop foreign keys pointing to administradores using dynamic SQL for SQL Server
            try:
                conn.execute(text("""
                    DECLARE @ConstraintName nvarchar(200)
                    SELECT @ConstraintName = Name FROM sys.foreign_keys
                    WHERE parent_object_id = object_id('socios') AND referenced_object_id = object_id('administradores')
                    
                    IF @ConstraintName IS NOT NULL
                    EXEC('ALTER TABLE socios DROP CONSTRAINT ' + @ConstraintName)
                """))
            except Exception as e:
                print("No se pudo borrar FK de socios dinamicamente:", e)
            
            try:
                conn.execute(text("""
                    DECLARE @ConstraintNameRut nvarchar(200)
                    SELECT @ConstraintNameRut = Name FROM sys.foreign_keys
                    WHERE parent_object_id = object_id('rutinas') AND referenced_object_id = object_id('administradores')
                    
                    IF @ConstraintNameRut IS NOT NULL
                    EXEC('ALTER TABLE rutinas DROP CONSTRAINT ' + @ConstraintNameRut)
                """))
            except Exception as e:
                print("No se pudo borrar FK de rutinas dinamicamente:", e)

            # Copy all entrenadores to the new table

            # We keep the same ID so foreign keys in rutinas and socios still work
            # Enable identity insert for SQL Server
            try:
                conn.execute(text("SET IDENTITY_INSERT entrenadores ON"))
            except Exception as e:
                print("No se pudo hacer SET IDENTITY_INSERT ON (quizas no es SQL Server). Continuamos...")

            try:
                conn.execute(text("""
                    INSERT INTO entrenadores (id, nombre, apellido, email, password_hash, telefono, dni, legajo, especialidades, sucursal_id, activo, created_at, updated_at)
                    SELECT id, nombre, apellido, email, password_hash, telefono, dni, legajo, especialidades, sucursal_id, activo, created_at, updated_at
                    FROM administradores
                    WHERE rol = 'entrenador' OR rol IS NULL
                """))
                print("Datos copiados exitosamente.")
            except Exception as e:
                print("Los datos ya fueron copiados o hubo un error al insertar:", str(e))
            
            try:
                conn.execute(text("SET IDENTITY_INSERT entrenadores OFF"))
            except Exception as e:
                pass

            
            # Delete entrenadores from administradores table
            try:
                conn.execute(text("""
                    DELETE FROM administradores
                    WHERE rol = 'entrenador' OR rol IS NULL
                """))
                print("Datos antiguos eliminados de la tabla administradores.")
            except Exception as e:
                print("No se pudieron eliminar los antiguos (quizas ya se borraron o hay otra restriccion):", str(e))

            # Add new foreign keys
            try:
                conn.execute(text("""
                    ALTER TABLE socios 
                    ADD CONSTRAINT FK_socios_entrenadores 
                    FOREIGN KEY (profesor_id) REFERENCES entrenadores(id)
                """))
                conn.execute(text("""
                    ALTER TABLE rutinas 
                    ADD CONSTRAINT FK_rutinas_entrenadores 
                    FOREIGN KEY (entrenador_id) REFERENCES entrenadores(id)
                """))
                print("Nuevas restricciones de clave foranea agregadas.")
            except Exception as e:
                print("No se pudieron agregar las claves foraneas (pueden ya existir):", str(e))

            
    print("Migración completada exitosamente.")

if __name__ == "__main__":
    migrate()
