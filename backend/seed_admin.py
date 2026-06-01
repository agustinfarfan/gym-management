"""
Script para insertar el administrador inicial en la base de datos.
Ejecutar una sola vez: python seed_admin.py
"""
from app.database import SessionLocal, init_db
from app.models.admin import Administrador
from app.utils.security import hash_password


def seed():
    init_db()
    db = SessionLocal()
    try:
        # Verificar si ya existe un admin
        existing = db.query(Administrador).filter(
            Administrador.email == "admin@gimnasio.com"
        ).first()

        if existing:
            print("INFO: Ya existe un admin con ese email. No se creó duplicado.")
            return

        admin = Administrador(
            nombre="Admin",
            apellido="Principal",
            email="admin@gimnasio.com",
            password_hash=hash_password("admin123"),
            dni="00000000",
            rol="admin",
            activo=True,
        )
        db.add(admin)
        db.commit()
        print("SUCCESS: Admin creado exitosamente:")
        print(f"   Email:    admin@gimnasio.com")
        print(f"   Password: admin123")
        print(f"   Rol:      admin")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
