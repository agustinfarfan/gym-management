from sqlalchemy.orm import Session
from sqlalchemy import or_, func as sql_func
from typing import Optional
from datetime import date, timedelta
from decimal import Decimal

from app.models.socio import Socio
from app.models.pago import Pago
from app.models.plan import Plan
from app.schemas.socio import SocioCreate, SocioUpdate
from datetime import date, datetime
from app.utils.email import send_email


def crear_socio(db: Session, socio_data: SocioCreate) -> Socio:
    """
    Crea un socio nuevo. Si se indica plan_id:
      - Calcula fecha_vencimiento según los meses del plan.
      - Si monto_pago_inicial > 0, registra un pago confirmado.
      - Si monto_pago_inicial == 0 o None, queda en deuda (sin pago).
      - Si monto_pago_inicial < plan.precio, pago parcial → estado pago 'parcial'.
    """
    # Validar que no exista un socio con el mismo DNI
    if db.query(Socio).filter(Socio.dni == socio_data.dni).first():
        raise ValueError("Ya existe un socio con este DNI.")

    # Validar que no exista un socio con el mismo Email
    if db.query(Socio).filter(Socio.email == socio_data.email).first():
        raise ValueError("Ya existe un socio con este correo electrónico.")

    # Extraer campos extra que no pertenecen al modelo Socio
    monto_pago_inicial = socio_data.monto_pago_inicial
    metodo_pago = socio_data.metodo_pago or "efectivo"

    # Crear dict solo con campos del modelo Socio
    socio_dict = socio_data.model_dump(exclude={"monto_pago_inicial", "metodo_pago"})
    socio = Socio(**socio_dict)
    if not socio.estado:
        socio.estado = "activo"
    db.add(socio)
    db.flush()  # Obtener socio.id sin hacer commit

    plan = None
    if socio.plan_id:
        plan = db.query(Plan).filter(Plan.id == socio.plan_id).first()

    if monto_pago_inicial is not None:
        if not plan and monto_pago_inicial > 0:
            raise ValueError("No se puede registrar un pago inicial sin seleccionar un plan.")
        if plan:
            if monto_pago_inicial < 0:
                raise ValueError("El monto de pago inicial no puede ser negativo.")
            if monto_pago_inicial > plan.precio:
                raise ValueError(f"El monto de pago inicial (${monto_pago_inicial}) no puede superar el precio del plan (${plan.precio}).")

    if plan:
        # Calcular fecha de vencimiento
        import calendar
        base = socio.fecha_inicio or date.today()
        m = base.month + plan.meses
        y = base.year
        while m > 12:
            m -= 12
            y += 1
        max_day = calendar.monthrange(y, m)[1]
        fecha_venc = date(y, m, min(base.day, max_day))

        if monto_pago_inicial and monto_pago_inicial > 0:
            # Registrar pago
            estado_pago = "confirmado" if monto_pago_inicial >= plan.precio else "parcial"
            observaciones = None
            if monto_pago_inicial < plan.precio:
                faltante = round(plan.precio - monto_pago_inicial, 2)
                observaciones = f"Pago parcial al registrarse. Faltante: ${faltante}"
            
            pago = Pago(
                socio_id=socio.id,
                monto=Decimal(str(monto_pago_inicial)),
                fecha_vencimiento=fecha_venc,
                estado=estado_pago,
                metodo_pago=metodo_pago,
                observaciones=observaciones,
            )
            db.add(pago)
        else:
            # Sin pago → registrar pago en $0 con estado 'parcial' para tracking
            pago = Pago(
                socio_id=socio.id,
                monto=Decimal("0"),
                fecha_vencimiento=fecha_venc,
                estado="parcial",
                metodo_pago=metodo_pago,
                observaciones=f"Sin pago al registrarse. Deuda total: ${plan.precio}",
            )
            db.add(pago)

    db.commit()
    db.refresh(socio)
    
    # Actualizar estado_cuenta inmediatamente
    actualizar_estado_socio(db, socio.id)
    db.refresh(socio)
    
    return socio


def obtener_socios(
    db: Session,
    estado: Optional[str] = None,
    sucursal_id: Optional[int] = None,
    search: Optional[str] = None,
    estado_cuenta: Optional[str] = None,
    plan_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
) -> list[Socio]:
    query = db.query(Socio)
    if estado:
        query = query.filter(Socio.estado == estado)
    if estado_cuenta:
        query = query.filter(Socio.estado_cuenta == estado_cuenta)
    if sucursal_id:
        query = query.filter(Socio.sucursal_id == sucursal_id)
    if plan_id:
        query = query.filter(Socio.plan_id == plan_id)
    if search:
        query = query.filter(
            or_(
                Socio.nombre.ilike(f"{search}%"),
                Socio.apellido.ilike(f"{search}%"),
                Socio.dni.ilike(f"{search}%"),
                Socio.email.ilike(f"{search}%"),
            )
        )
    return query.order_by(Socio.id).offset(skip).limit(limit).all()


def obtener_socio(db: Session, socio_id: int) -> Socio | None:
    return db.query(Socio).filter(Socio.id == socio_id).first()


def actualizar_socio(db: Session, socio_id: int, data: SocioUpdate) -> Socio | None:
    socio = db.query(Socio).filter(Socio.id == socio_id).first()
    if not socio:
        return None

    # Validar que no se duplique el correo de otro socio si se intenta cambiar
    if data.email:
        socio_duplicado = db.query(Socio).filter(Socio.email == data.email, Socio.id != socio_id).first()
        if socio_duplicado:
            raise ValueError("Ya existe un socio con este correo electrónico.")

    force_estado = None
    if data.estado is not None and data.estado != socio.estado:
        force_estado = data.estado

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(socio, key, value)
    db.commit()
    
    # Actualizar estado_cuenta por si cambiaron fechas o planes
    actualizar_estado_socio(db, socio.id, force_estado=force_estado)
    db.refresh(socio)
    
    return socio


def baja_socio(db: Session, socio_id: int) -> Socio | None:
    socio = db.query(Socio).filter(Socio.id == socio_id).first()
    if not socio:
        return None
    
    # Guardar en el historial
    from app.models.historial_socio import HistorialSocio
    historial = HistorialSocio(
        socio_id_original=socio.id,
        nombre=socio.nombre,
        apellido=socio.apellido,
        email=socio.email,
        dni=socio.dni,
        fecha_alta_original=socio.fecha_alta,
        motivo_baja="Baja solicitada por administrador"
    )
    db.add(historial)
    
    # Eliminar completamente (activará borrado en cascada para pagos y rutinas)
    db.delete(socio)
    db.commit()
    return socio


def obtener_estado_cuotas(db: Session, socio_id: Optional[int] = None) -> list[dict]:
    """
    Retorna estado de cuotas con información de plan, monto pagado, faltante
    y porcentaje para la barra de progreso.
    """
    query = db.query(Socio).filter(or_(Socio.estado.in_(["activo", "inactivo", "suspendido"]), Socio.estado == None))
    if socio_id:
        query = query.filter(Socio.id == socio_id)
    socios = query.all()
    resultados = []
    hoy = date.today()
    limite_por_vencer = hoy + timedelta(days=7)

    for s in socios:
        # Obtener el último pago con vencimiento (confirmado o parcial)
        ultimo_pago = (
            db.query(Pago)
            .filter(
                Pago.socio_id == s.id,
                Pago.estado.in_(["confirmado", "parcial"])
            )
            .order_by(Pago.fecha_vencimiento.desc())
            .first()
        )
        
        fecha_venc = None
        
        if ultimo_pago and ultimo_pago.fecha_vencimiento:
            fecha_venc = ultimo_pago.fecha_vencimiento
        elif s.fecha_inicio:
            import calendar
            m = s.fecha_inicio.month + 1
            y = s.fecha_inicio.year
            if m > 12:
                m = 1
                y += 1
            max_day = calendar.monthrange(y, m)[1]
            fecha_venc = date(y, m, min(s.fecha_inicio.day, max_day))
        
        # Determinar plan info
        plan_nombre = None
        plan_precio = 0.0
        plan_meses = None
        if s.plan_id and s.plan:
            plan_nombre = s.plan.nombre
            plan_precio = float(s.plan.precio)
            plan_meses = s.plan.meses
        
        # Calcular monto pagado para la cuota actual (periodo vigente)
        # Sumamos todos los pagos confirmados + parciales del último periodo de vencimiento
        monto_pagado = 0.0
        if ultimo_pago and ultimo_pago.fecha_vencimiento:
            pagos_periodo = (
                db.query(sql_func.sum(Pago.monto))
                .filter(
                    Pago.socio_id == s.id,
                    Pago.fecha_vencimiento == ultimo_pago.fecha_vencimiento,
                    Pago.estado.in_(["confirmado", "parcial"])
                )
                .scalar()
            )
            monto_pagado = float(pagos_periodo) if pagos_periodo else 0.0
        
        monto_faltante = max(0, plan_precio - monto_pagado)
        porcentaje = min(100, (monto_pagado / plan_precio * 100)) if plan_precio > 0 else (100 if ultimo_pago and ultimo_pago.estado == "confirmado" else 0)

        # Determinar estado de cuota
        estado_cuota = "vencido"
        if fecha_venc:
            if monto_faltante > 0:
                if fecha_venc >= hoy:
                    estado_cuota = "pago_incompleto"
                else:
                    estado_cuota = "en_deuda"
            else: # monto_faltante <= 0
                if fecha_venc < hoy:
                    estado_cuota = "vencido"
                elif hoy <= fecha_venc <= limite_por_vencer:
                    estado_cuota = "por_vencer"
                else:
                    estado_cuota = "al_dia"
        
        resultados.append({
            "id": s.id,
            "nombre": s.nombre,
            "apellido": s.apellido,
            "email": s.email,
            "telefono": s.telefono,
            "dni": s.dni,
            "fecha_nacimiento": s.fecha_nacimiento,
            "sucursal_id": s.sucursal_id,
            "estado_socio": s.estado,
            "estado_cuota": estado_cuota,
            "fecha_vencimiento_actual": fecha_venc,
            "plan_nombre": plan_nombre,
            "plan_precio": plan_precio,
            "plan_meses": plan_meses,
            "monto_pagado": round(monto_pagado, 2),
            "monto_faltante": round(monto_faltante, 2),
            "porcentaje_pagado": round(porcentaje, 1),
        })
        
    return resultados
def sincronizar_estados_y_notificar(db: Session):
    hoy = date.today()
    estados_data = obtener_estado_cuotas(db)
    
    map_estado = {
        "vencido": "Vencida",
        "pago_incompleto": "Pago Incompleto",
        "por_vencer": "Por vencer",
        "al_dia": "Al día",
        "en_deuda": "En Deuda"
    }

    socios_dict = { s["id"]: s for s in estados_data }

    socios = db.query(Socio).filter(Socio.estado.in_(["activo", "inactivo", "suspendido"])).all()
    for socio in socios:
        info = socios_dict.get(socio.id)
        if not info:
            continue
            
        nuevo_estado = map_estado.get(info["estado_cuota"], "Al día")
        
        # Sincronizar estado general (Inactivo si está vencida o en deuda, Activo si regulariza)
        # Si es suspendido o inactivo (con pago al día), no se cambia automáticamente
        if socio.estado == "suspendido":
            nuevo_estado_general = "suspendido"
        elif socio.estado == "inactivo" and nuevo_estado not in ["Vencida", "En Deuda"]:
            nuevo_estado_general = "inactivo"
        else:
            nuevo_estado_general = "inactivo" if nuevo_estado in ["Vencida", "En Deuda"] else "activo"
        
        if socio.estado_cuenta != nuevo_estado or socio.estado != nuevo_estado_general:
            socio.estado_cuenta = nuevo_estado
            socio.estado = nuevo_estado_general
            db.commit()

        # Notificar
        fecha_venc = info.get("fecha_vencimiento_actual")
        if fecha_venc:
            dias_restantes = (fecha_venc - hoy).days
            if dias_restantes in (7, 3):
                plan_nombre = info.get("plan_nombre", "Tu plan")
                dias_texto = "7 días" if dias_restantes == 7 else "3 días"
                asunto = f"Aviso de Vencimiento de Cuota - Faltan {dias_texto}"
                cuerpo = f"Hola {socio.nombre},\n\nTe informamos que tu cuota correspondiente al plan '{plan_nombre}' está a punto de vencer en {dias_texto} (Fecha de vencimiento: {fecha_venc.strftime('%d/%m/%Y')}).\n\nPor favor, regulariza tu pago para evitar inconvenientes.\n\nSaludos,\nAdministración del Gimnasio."
                send_email(socio.email, asunto, cuerpo)

def actualizar_estado_socio(db: Session, socio_id: int, force_estado: Optional[str] = None):
    """Actualiza el estado de cuenta y estado general de un solo socio sin emitir notificaciones."""
    estados_data = obtener_estado_cuotas(db, socio_id=socio_id)
    if not estados_data:
        return
        
    info = estados_data[0]
    map_estado = {
        "vencido": "Vencida",
        "pago_incompleto": "Pago Incompleto",
        "por_vencer": "Por vencer",
        "al_dia": "Al día",
        "en_deuda": "En Deuda"
    }

    socio = db.query(Socio).filter(Socio.id == socio_id).first()
    if not socio:
        return

    nuevo_estado = map_estado.get(info["estado_cuota"], "Al día")
    
    if force_estado is not None:
        nuevo_estado_general = force_estado
    elif socio.estado == "suspendido":
        nuevo_estado_general = "suspendido"
    elif socio.estado == "inactivo" and nuevo_estado not in ["Vencida", "En Deuda"]:
        nuevo_estado_general = "inactivo"
    else:
        nuevo_estado_general = "inactivo" if nuevo_estado in ["Vencida", "En Deuda"] else "activo"

    if socio.estado_cuenta != nuevo_estado or socio.estado != nuevo_estado_general:
        socio.estado_cuenta = nuevo_estado
        socio.estado = nuevo_estado_general
        db.commit()
