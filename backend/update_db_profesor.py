from app.database import engine
from sqlalchemy import text

def update_db():
    try:
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE socios ADD profesor_id INT NULL"))
            conn.execute(text("ALTER TABLE socios ADD CONSTRAINT FK_socios_administradores FOREIGN KEY (profesor_id) REFERENCES administradores(id)"))
            print("Successfully added profesor_id column to socios table.")
    except Exception as e:
        print(f"Error updating database: {e}")

if __name__ == "__main__":
    update_db()
