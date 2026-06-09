"""
migrate_add_sucursal_id_qr.py

Script de migración: agrega la columna sucursal_id a la tabla qr_edificio
si no existe aún. Es seguro de correr múltiples veces (idempotente).
"""
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "gimnasio.db")


def main():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Verificar columnas actuales de qr_edificio
    cur.execute("PRAGMA table_info(qr_edificio)")
    cols = [row[1] for row in cur.fetchall()]
    print(f"Columnas actuales en qr_edificio: {cols}")

    # Verificar que la tabla sucursales existe
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='sucursales'")
    if not cur.fetchone():
        print("ERROR: La tabla 'sucursales' no existe todavía. Ejecutá el servidor una vez para que se cree.")
        conn.close()
        return

    # Agregar sucursal_id si no existe
    if "sucursal_id" not in cols:
        print("Agregando columna sucursal_id a qr_edificio...")
        cur.execute("""
            ALTER TABLE qr_edificio
            ADD COLUMN sucursal_id INTEGER REFERENCES sucursales(id)
        """)
        conn.commit()
        print("✅ Columna sucursal_id agregada correctamente.")
    else:
        print("ℹ️  La columna sucursal_id ya existe, no se requiere migración.")

    # Verificar columnas finales
    cur.execute("PRAGMA table_info(qr_edificio)")
    cols_final = [row[1] for row in cur.fetchall()]
    print(f"Columnas finales en qr_edificio: {cols_final}")

    conn.close()
    print("Migración completada.")


if __name__ == "__main__":
    main()
