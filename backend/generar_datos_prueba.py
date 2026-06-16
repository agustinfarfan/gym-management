import pandas as pd
import random
from datetime import datetime, timedelta
import os
import json

def generate_sample_data():
    # Nombres posibles para FKs
    planes = ["Plan Mensual", "Plan Premium", "Plan Anual"]
    sucursales = ["Sede Central"]
    
    nombres = ["Juan", "Maria", "Pedro", "Lucia", "Carlos", "Ana", "Miguel", "Sofia", "Diego", "Laura"]
    apellidos = ["Gomez", "Rodriguez", "Fernandez", "Lopez", "Martinez", "Gonzalez", "Perez", "Sanchez", "Romero", "Garcia"]
    
    # 2. Entrenadores (5 entrenadores)
    entrenadores_data = []
    entrenadores_emails = []
    for i in range(1, 6):
        nombre = random.choice(nombres)
        apellido = random.choice(apellidos)
        email = f"{nombre.lower()}.{apellido.lower()}{i}@gimnasio.com"
        entrenadores_emails.append(email)
        
        entrenadores_data.append({
            "nombre": nombre,
            "apellido": apellido,
            "email": email,
            "password": "password123",
            "dni": f"200000{i:02d}",
            "telefono": f"11556677{i:02d}",
            "legajo": f"PROF-00{i}",
            "especialidades": "Musculación, Crossfit" if i % 2 == 0 else "Yoga, Pilates",
            "rol": "entrenador",
            "activo": True
        })
        
    df_entrenadores = pd.DataFrame(entrenadores_data)

    # 1. Socios (50 socios)
    socios_data = []
    estados = ["activo", "inactivo", "suspendido"]
    estados_cuenta = ["Al Día", "Deudor", "Pago Incompleto"]
    
    for i in range(1, 51):
        estado = random.choice(estados)
        estado_cuenta = "Al Día" if estado == "activo" else random.choice(estados_cuenta)
        nombre = random.choice(nombres)
        apellido = random.choice(apellidos)
        email = f"{nombre.lower()}.{apellido.lower()}{i}@gmail.com"
        
        socios_data.append({
            "nombre": nombre,
            "apellido": apellido,
            "dni": f"300000{i:02d}",
            "telefono": f"11223344{i:02d}",
            "email": email,
            "fecha_nacimiento": (datetime.now() - timedelta(days=365 * random.randint(18, 50))).strftime("%Y-%m-%d"),
            "fecha_inicio": (datetime.now() - timedelta(days=random.randint(10, 300))).strftime("%Y-%m-%d"),
            "plan_de_cuota": random.choice(planes),
            "sucursal": random.choice(sucursales),
            "estado": estado,
            "estado_cuenta": estado_cuenta
        })
        
    df_socios = pd.DataFrame(socios_data)
    
    # 3. Pagos (Para los primeros 20 socios)
    pagos_data = []
    for i in range(1, 21):
        pagos_data.append({
            "monto": random.choice([15000.0, 20000.0, 25000.0]),
            "socio_dni": f"300000{i:02d}",
            "fecha_pago": datetime.now().strftime("%Y-%m-%d"),
            "metodo_pago": random.choice(["efectivo", "transferencia", "tarjeta"]),
            "estado": "confirmado"
        })
        
    df_pagos = pd.DataFrame(pagos_data)
    
    # 4. Rutinas (Asignadas a los primeros 10 socios, gestionadas por los entrenadores)
    rutinas_data = []
    for i in range(1, 11):
        # Generar JSON con lista de ejercicios
        ejercicios = [
            {"ejercicio": "Press Banca", "series": "4", "repeticiones": "10-12", "descanso": "90s", "observaciones": "Técnica controlada"},
            {"ejercicio": "Sentadilla", "series": "4", "repeticiones": "8-10", "descanso": "120s", "observaciones": "Bajar profundo"}
        ]
        rutinas_data.append({
            "nombre": f"Rutina Personalizada {i}",
            "descripcion": "Rutina de 4 días enfocada en fuerza e hipertrofia.",
            "socio_dni": f"300000{i:02d}",
            "entrenador_email": random.choice(entrenadores_emails),
            "fecha_inicio": datetime.now().strftime("%Y-%m-%d"),
            "fecha_fin": (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d"),
            "contenido": json.dumps(ejercicios)
        })
        
    df_rutinas = pd.DataFrame(rutinas_data)
    
    # Escribir a Excel
    filepath = os.path.join(os.getcwd(), "FormatoMigracionDatos.xlsx")
    with pd.ExcelWriter(filepath) as writer:
        df_socios.to_excel(writer, sheet_name="Socios", index=False)
        df_entrenadores.to_excel(writer, sheet_name="Entrenadores", index=False)
        df_pagos.to_excel(writer, sheet_name="Pagos", index=False)
        df_rutinas.to_excel(writer, sheet_name="Rutinas", index=False)
        
    print(f"Archivo generado exitosamente en: {filepath}")

if __name__ == "__main__":
    generate_sample_data()
