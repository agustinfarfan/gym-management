from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.engine import Engine
from sqlite3 import Connection as SQLite3Connection
from app.config import get_settings

settings = get_settings()

if settings.USE_SQLITE:
    from sqlalchemy import event
    engine = create_engine(
        settings.DATABASE_URL,
        connect_args={"check_same_thread": False, "timeout": 15},
        echo=False,
    )

    @event.listens_for(Engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        if isinstance(dbapi_connection, SQLite3Connection):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()
else:
    engine = create_engine(
        settings.DATABASE_URL,
        pool_pre_ping=True,
        pool_size=10,
        max_overflow=20,
        echo=False,
    )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def init_db():
    """Crea todas las tablas definidas en los modelos si no existen."""
    from app.models import socio, pago, admin, rutina, sucursal, historial_socio, qr_edificio  # noqa: F401
    Base.metadata.create_all(bind=engine)
    
    # Seeders para Administradores
    db = SessionLocal()
    from app.models.admin import Administrador
    
    try:
        if not db.query(Administrador).first():
            from app.utils.security import hash_password
            default_admin = Administrador(
                nombre="Admin",
                apellido="Principal",
                email="admin@gimnasio.com",
                password_hash=hash_password("admin123"),
                rol="admin",
                activo=True
            )
            db.add(default_admin)
            db.commit()
    except Exception as e:
        print(f"Error seeding database: {e}")
        db.rollback()
    finally:
        db.close()
