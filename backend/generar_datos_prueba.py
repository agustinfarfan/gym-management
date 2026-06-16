import pandas as pd
import random
from datetime import datetime, timedelta
import os
import json

def generate_sample_data():
    nombres = ["Juan", "Maria", "Pedro", "Lucia", "Carlos", "Ana", "Miguel", "Sofia", "Diego", "Laura"]
    apellidos = ["Gomez", "Rodriguez", "Fernandez", "Lopez", "Martinez", "Gonzalez", "Perez", "Sanchez", "Romero", "Garcia"]
    
    # 1. Sucursales
    sucursales_data = [
        {"nombre": "Sede Central", "direccion": "Av. Corrientes 1234", "telefono": "1122334455", "activo": True},
        {"nombre": "Sede Norte", "direccion": "Av. Cabildo 4321", "telefono": "1155443322", "activo": True}
    ]
    df_sucursales = pd.DataFrame(sucursales_data)
    
    # 2. Planes
    planes_data = [
        {"nombre": "Plan Mensual", "meses": 1, "precio": 15000.0, "estado": "activo"},
        {"nombre": "Plan Trimestral", "meses": 3, "precio": 40000.0, "estado": "activo"},
        {"nombre": "Plan Semestral", "meses": 6, "precio": 75000.0, "estado": "activo"},
        {"nombre": "Plan Anual", "meses": 12, "precio": 140000.0, "estado": "activo"}
    ]
    df_planes = pd.DataFrame(planes_data)
    planes_nombres = [p["nombre"] for p in planes_data]

    # 3. Administradores (incluye administradores y entrenadores)
    admin_data = []
    entrenadores_emails = []
    # Generar 2 administradores
    for i in range(1, 3):
        nombre = random.choice(nombres)
        apellido = random.choice(apellidos)
        email = f"admin{i}@{nombre.lower()}{apellido.lower()}.com"
        admin_data.append({
            "nombre": nombre,
            "apellido": apellido,
            "email": email,
            "password": "admin",
            "telefono": f"11444455{i:02d}",
            "dni": f"100000{i:02d}",
            "legajo": f"ADM-00{i}",
            "especialidades": "",
            "rol": "administrador",
            "sucursal_nombre": "Sede Central",
            "activo": True
        })
    
    # Generar 5 entrenadores
    for i in range(1, 6):
        nombre = random.choice(nombres)
        apellido = random.choice(apellidos)
        email = f"{nombre.lower()}.{apellido.lower()}{i}@gimnasio.com"
        entrenadores_emails.append(email)
        
        admin_data.append({
            "nombre": nombre,
            "apellido": apellido,
            "email": email,
            "password": "password123",
            "dni": f"200000{i:02d}",
            "telefono": f"11556677{i:02d}",
            "legajo": f"PROF-00{i}",
            "especialidades": "Musculación, Crossfit" if i % 2 == 0 else "Yoga, Pilates",
            "rol": "entrenador",
            "sucursal_nombre": "Sede Central",
            "activo": True
        })
        
    df_administradores = pd.DataFrame(admin_data)

    # 4. Socios (50 socios)
    socios_data = []
    estados = ["activo", "inactivo", "suspendido"]
    estados_cuenta = ["Al Día", "Vencida", "En Deuda", "Pago Incompleto"]
    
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
            "plan_de_cuota": random.choice(planes_nombres),
            "sucursal": "Sede Central",
            "estado": estado,
            "estado_cuenta": estado_cuenta
        })
        
    df_socios = pd.DataFrame(socios_data)
    
    # 5. Pagos (Para los primeros 20 socios)
    pagos_data = []
    for i in range(1, 21):
        pagos_data.append({
            "monto": random.choice([15000.0, 40000.0, 75000.0]),
            "socio_dni": f"300000{i:02d}",
            "fecha_pago": datetime.now().strftime("%Y-%m-%d"),
            "metodo_pago": random.choice(["efectivo", "transferencia", "tarjeta"]),
            "estado": "confirmado",
            "observaciones": ""
        })
        
    df_pagos = pd.DataFrame(pagos_data)
    
    # 6. Rutinas
    rutinas_data = []
    for i in range(1, 11):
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

    # 7. HistorialEstadoCuenta
    historial_cuenta_data = []
    for i in range(1, 11):
        historial_cuenta_data.append({
            "socio_dni": f"300000{i:02d}",
            "mes": datetime.now().month,
            "anio": datetime.now().year,
            "estado": random.choice(["Pagó", "No pagó"]),
            "observaciones": "Generado automáticamente"
        })
    df_historial_cuenta = pd.DataFrame(historial_cuenta_data)

    # 8. HistorialSocio (Bajas)
    historial_socio_data = []
    for i in range(51, 56):
        nombre = random.choice(nombres)
        apellido = random.choice(apellidos)
        email = f"{nombre.lower()}.{apellido.lower()}{i}@gmail.com"
        historial_socio_data.append({
            "socio_id_original": i,
            "nombre": nombre,
            "apellido": apellido,
            "email": email,
            "dni": f"300000{i:02d}",
            "fecha_alta_original": (datetime.now() - timedelta(days=365)).strftime("%Y-%m-%d"),
            "fecha_baja": datetime.now().strftime("%Y-%m-%d"),
            "motivo_baja": random.choice(["Falta de pago", "Mudanza", "Decisión personal"])
        })
    df_historial_socio = pd.DataFrame(historial_socio_data)
    
    # Escribir a Excel
    filepath = os.path.join(os.getcwd(), "FormatoMigracionDatos.xlsx")
    with pd.ExcelWriter(filepath) as writer:
        df_sucursales.to_excel(writer, sheet_name="Sucursales", index=False)
        df_planes.to_excel(writer, sheet_name="Planes", index=False)
        df_administradores.to_excel(writer, sheet_name="Administradores", index=False)
        df_socios.to_excel(writer, sheet_name="Socios", index=False)
        df_pagos.to_excel(writer, sheet_name="Pagos", index=False)
        df_rutinas.to_excel(writer, sheet_name="Rutinas", index=False)
        df_historial_cuenta.to_excel(writer, sheet_name="HistorialEstadoCuenta", index=False)
        df_historial_socio.to_excel(writer, sheet_name="HistorialSocio", index=False)
        
    print(f"Archivo generado exitosamente en: {filepath}")

if __name__ == "__main__":
    generate_sample_data()
