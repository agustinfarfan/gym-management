import pandas as pd
from fastapi import UploadFile, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from datetime import datetime, date
from decimal import Decimal
import numpy as np
import io

from app.models.socio import Socio
from app.models.admin import Administrador
from app.models.rutina import Rutina
from app.models.pago import Pago
from app.models.plan import Plan
from app.models.sucursal import Sucursal
from app.models.historial_cuenta import HistorialEstadoCuenta
from app.models.historial_socio import HistorialSocio
from app.utils.security import hash_password

def _clean_value(val):
    if pd.isna(val):
        return None
    return val

def _parse_date(val):
    if pd.isna(val):
        return None
    if isinstance(val, (datetime, date)):
        return val
    try:
        return pd.to_datetime(val).date()
    except Exception:
        return None

def process_import(file: UploadFile, db: Session):
    try:
        contents = file.file.read()
        filename = file.filename.lower()
        
        if filename.endswith(".csv"):
            df_dict = {"Data": pd.read_csv(io.BytesIO(contents))}
        elif filename.endswith((".xls", ".xlsx")):
            df_dict = pd.read_excel(io.BytesIO(contents), sheet_name=None)
        else:
            raise HTTPException(status_code=400, detail="Formato de archivo no soportado. Use .csv, .xls o .xlsx")
            
        report = {
            "socios_insertados": 0,
            "entrenadores_insertados": 0,
            "administradores_insertados": 0,
            "rutinas_insertadas": 0,
            "pagos_insertados": 0,
            "sucursales_insertadas": 0,
            "planes_insertados": 0,
            "historial_cuenta_insertado": 0,
            "historial_socios_insertado": 0,
            "errores": []
        }

        for sheet_name, df in df_dict.items():
            df.columns = [str(c).strip().lower() for c in df.columns]
            
            for index, row in df.iterrows():
                row_num = index + 2
                
                try:
                    s_name = sheet_name.lower()
                    if "entrenadores" in s_name or ("rol" in df.columns and "especialidades" in df.columns):
                        _procesar_entrenador(row, db, report, row_num)
                    elif "administradores" in s_name or ("rol" in df.columns and "especialidades" not in df.columns):
                        _procesar_administrador(row, db, report, row_num)
                    elif "sucursales" in s_name or "direccion" in df.columns:
                        _procesar_sucursal(row, db, report, row_num)
                    elif "planes" in s_name or ("meses" in df.columns and "precio" in df.columns):
                        _procesar_plan(row, db, report, row_num)
                    elif "socios" in s_name or ("estado_cuenta" in df.columns or "dni" in df.columns):
                        if "monto" not in df.columns and "motivo_baja" not in df.columns:
                            _procesar_socio(row, db, report, row_num)
                    elif "rutinas" in s_name or ("contenido" in df.columns and "descripcion" in df.columns):
                        _procesar_rutina(row, db, report, row_num)
                    elif "pagos" in s_name or ("monto" in df.columns and "metodo_pago" in df.columns):
                        _procesar_pago(row, db, report, row_num)
                    elif "historial_estado_cuenta" in s_name or ("mes" in df.columns and "anio" in df.columns):
                        _procesar_historial_cuenta(row, db, report, row_num)
                    elif "historial_socios" in s_name or "motivo_baja" in df.columns:
                        _procesar_historial_socio(row, db, report, row_num)
                        
                except Exception as e:
                    report["errores"].append(f"Fila {row_num} (Hoja {sheet_name}): {str(e)}")

        if len(report["errores"]) > 0:
            db.rollback()
            raise HTTPException(status_code=400, detail={"mensaje": "Migración fallida por errores en los datos", "reporte": report})

        db.commit()
        
        from app.services.socio_service import sincronizar_estados_y_notificar
        sincronizar_estados_y_notificar(db)
        
        return {"mensaje": "Migración completada con éxito", "reporte": report}

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error inesperado: {str(e)}")


def _procesar_entrenador(row, db: Session, report: dict, row_num: int):
    email = _clean_value(row.get("email"))
    dni_val = _clean_value(row.get("dni"))
    if isinstance(dni_val, float):
        dni_val = int(dni_val)
    dni = str(dni_val)
    if not email:
        raise ValueError("El email es obligatorio para Entrenadores.")
    
    exist = db.query(Administrador).filter(Administrador.email == email).first()
    if exist:
        if _clean_value(row.get("nombre")): exist.nombre = str(_clean_value(row.get("nombre")))
        if _clean_value(row.get("apellido")): exist.apellido = str(_clean_value(row.get("apellido")))
        if _clean_value(row.get("telefono")): exist.telefono = str(_clean_value(row.get("telefono")))
        if dni and dni != "None": exist.dni = dni
        if _clean_value(row.get("legajo")): exist.legajo = str(_clean_value(row.get("legajo")))
        if _clean_value(row.get("especialidades")): exist.especialidades = str(_clean_value(row.get("especialidades")))
        
        sucursal_val = _clean_value(row.get("sucursal"))
        if sucursal_val:
            sucursal = db.query(Sucursal).filter(Sucursal.nombre.ilike(f"%{str(sucursal_val)}%")).first()
            if sucursal: exist.sucursal_id = sucursal.id
            
        if _clean_value(row.get("activo")) is not None: exist.activo = bool(_clean_value(row.get("activo")))
        db.flush()
        report["entrenadores_insertados"] += 1
        return
    
    sucursal_id = None
    sucursal_val = _clean_value(row.get("sucursal"))
    if sucursal_val:
        sucursal = db.query(Sucursal).filter(Sucursal.nombre.ilike(f"%{str(sucursal_val)}%")).first()
        if sucursal: sucursal_id = sucursal.id
        
    nuevo_entrenador = Administrador(
        nombre=str(_clean_value(row.get("nombre", ""))),
        apellido=str(_clean_value(row.get("apellido", ""))),
        email=email,
        password_hash=hash_password(str(_clean_value(row.get("password", "123456")))),
        telefono=str(_clean_value(row.get("telefono"))) if _clean_value(row.get("telefono")) else None,
        dni=dni if dni != "None" else None,
        legajo=str(_clean_value(row.get("legajo"))) if _clean_value(row.get("legajo")) else None,
        especialidades=str(_clean_value(row.get("especialidades"))) if _clean_value(row.get("especialidades")) else None,
        sucursal_id=sucursal_id,
        rol="entrenador",
        activo=bool(_clean_value(row.get("activo", True)))
    )
    db.add(nuevo_entrenador)
    db.flush()
    report["entrenadores_insertados"] += 1


def _procesar_administrador(row, db: Session, report: dict, row_num: int):
    email = _clean_value(row.get("email"))
    dni_val = _clean_value(row.get("dni"))
    if isinstance(dni_val, float):
        dni_val = int(dni_val)
    dni = str(dni_val)
    if not email:
        raise ValueError("El email es obligatorio para Administradores.")
    
    exist = db.query(Administrador).filter(Administrador.email == email).first()
    if exist:
        if _clean_value(row.get("nombre")): exist.nombre = str(_clean_value(row.get("nombre")))
        if _clean_value(row.get("apellido")): exist.apellido = str(_clean_value(row.get("apellido")))
        if _clean_value(row.get("telefono")): exist.telefono = str(_clean_value(row.get("telefono")))
        if dni and dni != "None": exist.dni = dni
        if _clean_value(row.get("rol")): exist.rol = str(_clean_value(row.get("rol")))
        
        sucursal_val = _clean_value(row.get("sucursal"))
        if sucursal_val:
            sucursal = db.query(Sucursal).filter(Sucursal.nombre.ilike(f"%{str(sucursal_val)}%")).first()
            if sucursal: exist.sucursal_id = sucursal.id
            
        if _clean_value(row.get("activo")) is not None: exist.activo = bool(_clean_value(row.get("activo")))
        db.flush()
        report["administradores_insertados"] += 1
        return
    
    sucursal_id = None
    sucursal_val = _clean_value(row.get("sucursal"))
    if sucursal_val:
        sucursal = db.query(Sucursal).filter(Sucursal.nombre.ilike(f"%{str(sucursal_val)}%")).first()
        if sucursal: sucursal_id = sucursal.id
        
    nuevo_admin = Administrador(
        nombre=str(_clean_value(row.get("nombre", ""))),
        apellido=str(_clean_value(row.get("apellido", ""))),
        email=email,
        password_hash=hash_password(str(_clean_value(row.get("password", "123456")))),
        telefono=str(_clean_value(row.get("telefono"))) if _clean_value(row.get("telefono")) else None,
        dni=dni if dni != "None" else None,
        rol=str(_clean_value(row.get("rol"))) if _clean_value(row.get("rol")) else None,
        sucursal_id=sucursal_id,
        activo=bool(_clean_value(row.get("activo", True)))
    )
    db.add(nuevo_admin)
    db.flush()
    report["administradores_insertados"] += 1


def _procesar_sucursal(row, db: Session, report: dict, row_num: int):
    nombre = _clean_value(row.get("nombre"))
    if not nombre:
        raise ValueError("El nombre es obligatorio para Sucursales.")
        
    exist = db.query(Sucursal).filter(Sucursal.nombre == str(nombre)).first()
    if exist:
        if _clean_value(row.get("direccion")): exist.direccion = str(_clean_value(row.get("direccion")))
        if _clean_value(row.get("telefono")): exist.telefono = str(_clean_value(row.get("telefono")))
        if _clean_value(row.get("activo")) is not None: exist.activo = bool(_clean_value(row.get("activo")))
        db.flush()
        report["sucursales_insertadas"] += 1
        return
        
    nueva_sucursal = Sucursal(
        nombre=str(nombre),
        direccion=str(_clean_value(row.get("direccion"))) if _clean_value(row.get("direccion")) else None,
        telefono=str(_clean_value(row.get("telefono"))) if _clean_value(row.get("telefono")) else None,
        activo=bool(_clean_value(row.get("activo", True))) if _clean_value(row.get("activo")) is not None else None
    )
    db.add(nueva_sucursal)
    db.flush()
    report["sucursales_insertadas"] += 1


def _procesar_plan(row, db: Session, report: dict, row_num: int):
    nombre = _clean_value(row.get("nombre"))
    if not nombre:
        raise ValueError("El nombre es obligatorio para Planes.")
        
    exist = db.query(Plan).filter(Plan.nombre == str(nombre)).first()
    if exist:
        if _clean_value(row.get("meses")) is not None: exist.meses = int(_clean_value(row.get("meses")))
        if _clean_value(row.get("precio")) is not None: exist.precio = float(_clean_value(row.get("precio")))
        if _clean_value(row.get("estado")): exist.estado = str(_clean_value(row.get("estado")))
        db.flush()
        report["planes_insertados"] += 1
        return
        
    nuevo_plan = Plan(
        nombre=str(nombre),
        meses=int(_clean_value(row.get("meses", 1))),
        precio=float(_clean_value(row.get("precio", 0))),
        estado=str(_clean_value(row.get("estado"))) if _clean_value(row.get("estado")) else None
    )
    db.add(nuevo_plan)
    db.flush()
    report["planes_insertados"] += 1


def _procesar_historial_cuenta(row, db: Session, report: dict, row_num: int):
    mes = _clean_value(row.get("mes"))
    anio = _clean_value(row.get("anio"))
    estado = _clean_value(row.get("estado"))
    
    if mes is None or anio is None or not estado:
        raise ValueError("Mes, año y estado son obligatorios para HistorialEstadoCuenta.")
        
    socio_dni_val = _clean_value(row.get("socio_dni"))
    if isinstance(socio_dni_val, float):
        socio_dni_val = int(socio_dni_val)
    socio_dni = str(socio_dni_val)
    socio_email = _clean_value(row.get("socio_email"))
    socio_id = None
    
    if socio_dni and socio_dni != "None":
        socio = db.query(Socio).filter(Socio.dni == socio_dni).first()
        if socio: socio_id = socio.id
    if not socio_id and socio_email:
        socio = db.query(Socio).filter(Socio.email == socio_email).first()
        if socio: socio_id = socio.id
        
    if not socio_id:
        raise ValueError("No se pudo identificar al socio (DNI o Email) para el historial de cuenta.")
        
    exist = db.query(HistorialEstadoCuenta).filter(
        HistorialEstadoCuenta.socio_id == socio_id,
        HistorialEstadoCuenta.mes == int(mes),
        HistorialEstadoCuenta.anio == int(anio)
    ).first()
    
    if exist:
        exist.estado = str(estado)
        if _clean_value(row.get("observaciones")): exist.observaciones = str(_clean_value(row.get("observaciones")))
        db.flush()
        report["historial_cuenta_insertado"] += 1
        return
        
    nuevo_historial = HistorialEstadoCuenta(
        socio_id=socio_id,
        mes=int(mes),
        anio=int(anio),
        estado=str(estado),
        observaciones=str(_clean_value(row.get("observaciones"))) if _clean_value(row.get("observaciones")) else None
    )
    db.add(nuevo_historial)
    db.flush()
    report["historial_cuenta_insertado"] += 1


def _procesar_historial_socio(row, db: Session, report: dict, row_num: int):
    socio_id_original = _clean_value(row.get("socio_id_original"))
    nombre = _clean_value(row.get("nombre"))
    apellido = _clean_value(row.get("apellido"))
    email = _clean_value(row.get("email"))
    dni_val = _clean_value(row.get("dni"))
    if isinstance(dni_val, float):
        dni_val = int(dni_val)
    dni = str(dni_val)
    
    if socio_id_original is None or not nombre or not apellido or not email or dni == "None":
        raise ValueError("socio_id_original, nombre, apellido, email y dni son obligatorios para HistorialSocio.")
        
    nuevo_historial = HistorialSocio(
        socio_id_original=int(socio_id_original),
        nombre=str(nombre),
        apellido=str(apellido),
        email=str(email),
        dni=dni,
        fecha_alta_original=_parse_date(row.get("fecha_alta_original")),
        motivo_baja=str(_clean_value(row.get("motivo_baja"))) if _clean_value(row.get("motivo_baja")) else None
    )
    db.add(nuevo_historial)
    db.flush()
    report["historial_socios_insertado"] += 1


def _procesar_socio(row, db: Session, report: dict, row_num: int):
    email = _clean_value(row.get("email"))
    dni_val = _clean_value(row.get("dni"))
    if isinstance(dni_val, float):
        dni_val = int(dni_val)
    dni = str(dni_val)
    
    if not email or not dni or dni == "None":
        raise ValueError("Email y DNI son obligatorios para Socios.")
        
    plan_id = None
    plan_val = _clean_value(row.get("plan_de_cuota")) or _clean_value(row.get("plan"))
    if plan_val:
        plan = db.query(Plan).filter(Plan.nombre.ilike(f"%{str(plan_val)}%")).first()
        if plan: plan_id = plan.id

    sucursal_id = None
    sucursal_val = _clean_value(row.get("sucursal"))
    if sucursal_val:
        sucursal = db.query(Sucursal).filter(Sucursal.nombre.ilike(f"%{str(sucursal_val)}%")).first()
        if sucursal: sucursal_id = sucursal.id
        
    profesor_id = None
    profesor_val = _clean_value(row.get("profesor_email")) or _clean_value(row.get("profesor_de_cabecera"))
    if profesor_val:
        profesor = db.query(Administrador).filter(Administrador.email.ilike(f"%{str(profesor_val)}%")).first()
        if profesor: profesor_id = profesor.id

    exist = db.query(Socio).filter((Socio.email == email) | (Socio.dni == dni)).first()
    if exist:
        if _clean_value(row.get("nombre")): exist.nombre = str(_clean_value(row.get("nombre")))
        if _clean_value(row.get("apellido")): exist.apellido = str(_clean_value(row.get("apellido")))
        if _clean_value(row.get("telefono")): exist.telefono = str(_clean_value(row.get("telefono")))
        if _parse_date(row.get("fecha_nacimiento")): exist.fecha_nacimiento = _parse_date(row.get("fecha_nacimiento"))
        if _parse_date(row.get("fecha_inicio")): exist.fecha_inicio = _parse_date(row.get("fecha_inicio"))
        if _clean_value(row.get("estado")): exist.estado = str(_clean_value(row.get("estado")))
        if _clean_value(row.get("estado_cuenta")): exist.estado_cuenta = str(_clean_value(row.get("estado_cuenta")))
        if plan_id is not None: exist.plan_id = plan_id
        if sucursal_id is not None: exist.sucursal_id = sucursal_id
        if profesor_id is not None: exist.profesor_id = profesor_id
        db.flush()
        report["socios_insertados"] += 1
        return

    nuevo_socio = Socio(
        nombre=str(_clean_value(row.get("nombre", ""))),
        apellido=str(_clean_value(row.get("apellido", ""))),
        email=email,
        telefono=str(_clean_value(row.get("telefono"))) if _clean_value(row.get("telefono")) else None,
        dni=dni,
        fecha_nacimiento=_parse_date(row.get("fecha_nacimiento")),
        fecha_inicio=_parse_date(row.get("fecha_inicio")),
        estado=str(_clean_value(row.get("estado"))) if _clean_value(row.get("estado")) else None,
        estado_cuenta=str(_clean_value(row.get("estado_cuenta"))) if _clean_value(row.get("estado_cuenta")) else None,
        plan_id=plan_id,
        sucursal_id=sucursal_id,
        profesor_id=profesor_id
    )
    db.add(nuevo_socio)
    db.flush()
    report["socios_insertados"] += 1


def _procesar_rutina(row, db: Session, report: dict, row_num: int):
    nombre = _clean_value(row.get("nombre_rutina") or row.get("nombre"))
    if not nombre:
        raise ValueError("El nombre de la rutina es obligatorio.")
        
    socio_dni_val = _clean_value(row.get("socio_dni"))
    if isinstance(socio_dni_val, float):
        socio_dni_val = int(socio_dni_val)
    socio_dni = str(socio_dni_val)
    
    socio_id = None
    if socio_dni and socio_dni != "None":
        socio = db.query(Socio).filter(Socio.dni == socio_dni).first()
        if socio:
            socio_id = socio.id
        
    entrenador_email = _clean_value(row.get("entrenador_email"))
    entrenador_id = None
    if entrenador_email:
        entrenador = db.query(Administrador).filter(Administrador.email == entrenador_email).first()
        if entrenador:
            entrenador_id = entrenador.id

    exist_rutina = None
    if socio_id is not None:
        exist_rutina = db.query(Rutina).filter(
            Rutina.socio_id == socio_id,
            Rutina.nombre == str(nombre)
        ).first()
        
    if exist_rutina:
        if entrenador_id is not None: exist_rutina.entrenador_id = entrenador_id
        if _clean_value(row.get("descripcion")): exist_rutina.descripcion = str(_clean_value(row.get("descripcion")))
        if _parse_date(row.get("fecha_inicio")): exist_rutina.fecha_inicio = _parse_date(row.get("fecha_inicio"))
        if _parse_date(row.get("fecha_fin")): exist_rutina.fecha_fin = _parse_date(row.get("fecha_fin"))
        if _clean_value(row.get("estado")): exist_rutina.estado = str(_clean_value(row.get("estado")))
        if _clean_value(row.get("contenido")): exist_rutina.contenido = str(_clean_value(row.get("contenido")))
        db.flush()
        report["rutinas_insertadas"] += 1
        return

    nueva_rutina = Rutina(
        socio_id=socio_id,
        entrenador_id=entrenador_id,
        nombre=str(nombre),
        descripcion=str(_clean_value(row.get("descripcion"))) if _clean_value(row.get("descripcion")) else None,
        fecha_inicio=_parse_date(row.get("fecha_inicio")),
        fecha_fin=_parse_date(row.get("fecha_fin")),
        estado=str(_clean_value(row.get("estado"))) if _clean_value(row.get("estado")) else None,
        contenido=str(_clean_value(row.get("contenido"))) if _clean_value(row.get("contenido")) else None
    )
    db.add(nueva_rutina)
    db.flush()
    report["rutinas_insertadas"] += 1


def _procesar_pago(row, db: Session, report: dict, row_num: int):
    monto = _clean_value(row.get("monto"))
    if not monto:
        raise ValueError("El monto del pago es obligatorio.")
        
    socio_dni_val = _clean_value(row.get("socio_dni"))
    if isinstance(socio_dni_val, float):
        socio_dni_val = int(socio_dni_val)
    socio_dni = str(socio_dni_val)
    
    socio_id = None
    socio = None
    if socio_dni and socio_dni != "None":
        socio = db.query(Socio).filter(Socio.dni == socio_dni).first()
        if not socio:
            raise ValueError(f"Socio con DNI {socio_dni} no encontrado para registrar pago.")
        socio_id = socio.id
    else:
        raise ValueError("Se requiere el socio_dni para asignar el pago.")

    sucursal_id = None
    sucursal_val = _clean_value(row.get("sucursal"))
    if sucursal_val:
        sucursal = db.query(Sucursal).filter(Sucursal.nombre.ilike(f"%{str(sucursal_val)}%")).first()
        if sucursal: sucursal_id = sucursal.id

    f_pago_val = _parse_date(row.get("fecha_pago"))
    if f_pago_val and isinstance(f_pago_val, date) and not isinstance(f_pago_val, datetime):
        f_pago_val = datetime(f_pago_val.year, f_pago_val.month, f_pago_val.day)
    fecha_pago_final = f_pago_val or datetime.now()

    fecha_vencimiento = _parse_date(row.get("fecha_vencimiento"))
    if not fecha_vencimiento:
        import calendar
        meses = 1
        if socio and socio.plan_id:
            plan = db.query(Plan).filter(Plan.id == socio.plan_id).first()
            if plan:
                meses = plan.meses
        base_date = fecha_pago_final.date()
        m = base_date.month + meses
        y = base_date.year
        while m > 12:
            m -= 12
            y += 1
        max_day = calendar.monthrange(y, m)[1]
        fecha_vencimiento = base_date.replace(year=y, month=m, day=min(base_date.day, max_day))

    from sqlalchemy import func, Date as SqlDate
    exist_pago = db.query(Pago).filter(
        Pago.socio_id == socio_id,
        Pago.monto == Decimal(str(monto)),
        func.cast(Pago.fecha_pago, SqlDate) == fecha_pago_final.date()
    ).first()
    
    if exist_pago:
        exist_pago.fecha_vencimiento = fecha_vencimiento
        if _clean_value(row.get("estado")): exist_pago.estado = str(_clean_value(row.get("estado")))
        if _clean_value(row.get("metodo_pago")): exist_pago.metodo_pago = str(_clean_value(row.get("metodo_pago")))
        if _clean_value(row.get("observaciones")): exist_pago.observaciones = str(_clean_value(row.get("observaciones")))
        if sucursal_id is not None: exist_pago.sucursal_id = sucursal_id
        db.flush()
        report["pagos_insertados"] += 1
        return

    nuevo_pago = Pago(
        socio_id=socio_id,
        monto=Decimal(str(monto)),
        fecha_pago=fecha_pago_final,
        fecha_vencimiento=fecha_vencimiento,
        estado=str(_clean_value(row.get("estado"))) if _clean_value(row.get("estado")) else None,
        metodo_pago=str(_clean_value(row.get("metodo_pago"))) if _clean_value(row.get("metodo_pago")) else None,
        observaciones=str(_clean_value(row.get("observaciones"))) if _clean_value(row.get("observaciones")) else None,
        sucursal_id=sucursal_id
    )
    db.add(nuevo_pago)
    db.flush()
    report["pagos_insertados"] += 1
