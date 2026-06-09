import os
import sys
import json
import random
import unicodedata
from datetime import datetime, timedelta

# Aseguramos que podamos importar app
sys.path.append(os.getcwd())

from sqlalchemy.orm import Session
from app.database import engine, Base, init_db, SessionLocal
from app.models.admin import Administrador

def reset_db():
    print("Eliminando tablas existentes...")
    try:
        with engine.connect() as conn:
            from sqlalchemy import text
            # Borrar tablas en el orden correcto para evitar problemas de FK
            tablas_a_borrar = [
                'pagos',
                'rutinas',
                'historial_estado_cuenta',
                'historial_socios',
                'socios',
                'entrenadores',
                'administradores',
                'qr_edificio',
                'planes',
                'sucursales'
            ]
            for tabla in tablas_a_borrar:
                try:
                    conn.execute(text(f"IF OBJECT_ID('{tabla}', 'U') IS NOT NULL DROP TABLE {tabla}"))
                except Exception as e:
                    print(f"Nota: No se pudo borrar {tabla} ({e})")
            conn.commit()
    except Exception as e:
        print(f"Nota: No se pudo borrar entrenadores manualmente ({e})")
        
    Base.metadata.drop_all(bind=engine)
    print("Creando tablas e inicializando seed...")
    init_db()

    # Nos aseguramos que admin quede
    db = SessionLocal()
    admin = db.query(Administrador).first()
    if not admin:
        print("Error: admin no fue creado.")
    db.close()
    print("Base de datos reseteada con exito.")

def normalize_email(nombre, apellido):
    # Remueve tildes y caracteres especiales, y convierte a minuscula
    text = f"{nombre}.{apellido}"
    text = unicodedata.normalize('NFKD', text).encode('ASCII', 'ignore').decode('utf-8')
    text = text.lower().replace(" ", "")
    # Para evitar repetidos, podemos sumar un num aleatorio pequeno al email si fuera necesario, pero con Faker es improbable que se repita en 100 datos
    return f"{text}{random.randint(1,999)}@ejemplo.com"

def generate_mock_data():
    import pandas as pd
    from faker import Faker
    
    fake = Faker('es_AR')
    
    estados_cuenta_validos = ["Vencida", "Pago Incompleto", "Por vencer", "Al día", "En Deuda"]
    estados_validos = ["activo", "inactivo", "suspendido"]

    # Generamos datos en el orden de las dependencias
    # 1. Sucursales (5)
    sucursales_data = []
    for _ in range(5):
        sucursales_data.append({
            "nombre": f"Sucursal {fake.city()}",
            "direccion": fake.address().replace('\n', ', '),
            "telefono": fake.phone_number()[:20],
            "activo": True
        })
    df_sucursales = pd.DataFrame(sucursales_data)

    # 2. Planes (10)
    planes_data = []
    for i in range(10):
        planes_data.append({
            "nombre": f"Plan {fake.word().capitalize()} {i+1}",
            "meses": random.choice([1, 3, 6, 12]),
            "precio": round(random.uniform(10000, 150000), 2),
            "estado": "activo"
        })
    df_planes = pd.DataFrame(planes_data)

    # 3. Administradores (10)
    admin_data = []
    for _ in range(10):
        nombre = fake.first_name()
        apellido = fake.last_name()
        admin_data.append({
            "nombre": nombre,
            "apellido": apellido,
            "email": normalize_email(nombre, apellido),
            "password": "password123",
            "telefono": fake.phone_number()[:20],
            "dni": str(fake.random_int(min=10000000, max=50000000)),
            "rol": "admin",
            "sucursal": random.choice(sucursales_data)["nombre"],
            "activo": True
        })
    df_admin = pd.DataFrame(admin_data)

    # 4. Entrenadores (25)
    entrenadores_data = []
    for _ in range(25):
        nombre = fake.first_name()
        apellido = fake.last_name()
        entrenadores_data.append({
            "nombre": nombre,
            "apellido": apellido,
            "email": normalize_email(nombre, apellido),
            "password": "password123",
            "telefono": fake.phone_number()[:20],
            "dni": str(fake.random_int(min=10000000, max=50000000)),
            "legajo": fake.bothify(text='PROF-####'),
            "especialidades": random.choice(["Musculación", "Crossfit", "Yoga", "Pilates", "Zumba"]),
            "sucursal": random.choice(sucursales_data)["nombre"],
            "activo": True
        })
    df_entrenadores = pd.DataFrame(entrenadores_data)

    # 5. Socios (50)
    socios_data = []
    for i in range(50):
        nombre = fake.first_name()
        apellido = fake.last_name()
        socios_data.append({
            "nombre": nombre,
            "apellido": apellido,
            "email": normalize_email(nombre, apellido),
            "telefono": fake.phone_number()[:20],
            "dni": str(fake.random_int(min=10000000, max=50000000)),
            "fecha_nacimiento": fake.date_of_birth(minimum_age=18, maximum_age=70).strftime("%Y-%m-%d"),
            "fecha_inicio": fake.date_between(start_date='-2y', end_date='today').strftime("%Y-%m-%d"),
            "estado": random.choice(estados_validos),
            "estado_cuenta": random.choice(estados_cuenta_validos),
            "plan_de_cuota": random.choice(planes_data)["nombre"],
            "sucursal": random.choice(sucursales_data)["nombre"],
            "profesor_email": random.choice(entrenadores_data)["email"]
        })
    df_socios = pd.DataFrame(socios_data)

    # 6. Pagos (50)
    pagos_data = []
    for _ in range(50):
        socio = random.choice(socios_data)
        fecha_pago = fake.date_between(start_date='-1y', end_date='today')
        pagos_data.append({
            "monto": random.choice([15000.0, 20000.0, 25000.0]),
            "socio_dni": socio["dni"],
            "fecha_pago": fecha_pago.strftime("%Y-%m-%d"),
            "fecha_vencimiento": (fecha_pago + timedelta(days=30)).strftime("%Y-%m-%d"),
            "estado": "confirmado",
            "metodo_pago": random.choice(["efectivo", "transferencia"]),
            "observaciones": fake.sentence(nb_words=5),
            "sucursal": socio["sucursal"]
        })
    df_pagos = pd.DataFrame(pagos_data)

    # 7. Rutinas (25)
    rutinas_data = []
    for i in range(25):
        socio = random.choice(socios_data)
        fecha_inicio = fake.date_between(start_date='-6m', end_date='today')
        ejercicios = [
            {"ejercicio": "Press Banca", "series": "4", "repeticiones": "10", "descanso": "90s", "observaciones": "Controlado"},
            {"ejercicio": "Sentadilla", "series": "4", "repeticiones": "8", "descanso": "120s", "observaciones": "Profundo"}
        ]
        # Make 5 routines as plantillas
        is_plantilla = i < 5
        rutinas_data.append({
            "nombre_rutina": f"{'Plantilla' if is_plantilla else 'Rutina'} {fake.word().capitalize()} {i+1}",
            "descripcion": fake.sentence(),
            "socio_dni": None if is_plantilla else socio["dni"],
            "entrenador_email": None if is_plantilla else random.choice(entrenadores_data)["email"],
            "fecha_inicio": None if is_plantilla else fecha_inicio.strftime("%Y-%m-%d"),
            "fecha_fin": None if is_plantilla else (fecha_inicio + timedelta(days=30)).strftime("%Y-%m-%d"),
            "estado": "activa",
            "contenido": json.dumps(ejercicios)
        })
    df_rutinas = pd.DataFrame(rutinas_data)

    # 8. Historial Estado Cuenta (25)
    hist_cuenta_data = []
    for _ in range(25):
        socio = random.choice(socios_data)
        hist_cuenta_data.append({
            "socio_dni": socio["dni"],
            "socio_email": socio["email"],
            "mes": fake.random_int(min=1, max=12),
            "anio": fake.random_int(min=2023, max=2024),
            "estado": random.choice(estados_cuenta_validos),
            "observaciones": fake.sentence(nb_words=4)
        })
    df_hist_cuenta = pd.DataFrame(hist_cuenta_data)

    # 9. Historial Socios (50)
    hist_socios_data = []
    for i in range(50):
        nombre = fake.first_name()
        apellido = fake.last_name()
        hist_socios_data.append({
            "socio_id_original": i + 1,
            "nombre": nombre,
            "apellido": apellido,
            "email": normalize_email(nombre, apellido),
            "dni": str(fake.random_int(min=10000000, max=50000000)),
            "fecha_alta_original": fake.date_between(start_date='-3y', end_date='-1y').strftime("%Y-%m-%d"),
            "motivo_baja": fake.sentence(nb_words=6)
        })
    df_hist_socios = pd.DataFrame(hist_socios_data)

    # Escribir a Excel
    filepath = os.path.join(os.getcwd(), "datos_migracion_prueba_v4.xlsx")
    with pd.ExcelWriter(filepath) as writer:
        df_sucursales.to_excel(writer, sheet_name="Sucursales", index=False)
        df_planes.to_excel(writer, sheet_name="Planes", index=False)
        df_admin.to_excel(writer, sheet_name="Administradores", index=False)
        df_entrenadores.to_excel(writer, sheet_name="Entrenadores", index=False)
        df_socios.to_excel(writer, sheet_name="Socios", index=False)
        df_pagos.to_excel(writer, sheet_name="Pagos", index=False)
        df_rutinas.to_excel(writer, sheet_name="Rutinas", index=False)
        df_hist_cuenta.to_excel(writer, sheet_name="HistorialEstadoCuenta", index=False)
        df_hist_socios.to_excel(writer, sheet_name="HistorialSocios", index=False)

    print(f"Archivo Excel generado exitosamente: {filepath}")

if __name__ == "__main__":
    reset_db()
    generate_mock_data()
