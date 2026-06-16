from sqlalchemy.orm import Session
from sqlalchemy import func as sql_func, or_
from typing import Optional
from datetime import date
from decimal import Decimal

from app.models.pago import Pago
from app.models.socio import Socio
from app.models.plan import Plan
from app.schemas.pago import PagoCreate, PagoUpdate


def crear_pago(db: Session, pago_data: PagoCreate) -> Pago:
    """
    Crea un pago acumulativo. Lógica:
    - Si el socio no tiene cuota completamente pagada → usa la misma fecha_vencimiento.
    - Si el socio ya completó el pago → calcula la siguiente fecha_vencimiento según el plan.
    - El estado del pago se determina según si con este pago se completa o no la cuota.
    """
    socio = db.query(Socio).filter(Socio.id == pago_data.socio_id).first()
    plan = None
    plan_precio = 0.0
    if socio and socio.plan_id:
        plan = db.query(Plan).filter(Plan.id == socio.plan_id).first()
        if plan:
            plan_precio = float(plan.precio)

    # Obtener la fecha de vencimiento actual (del último periodo)
    ultimo_pago = (
        db.query(Pago)
        .filter(
            Pago.socio_id == pago_data.socio_id,
            Pago.estado.in_(["confirmado", "parcial"])
        )
        .order_by(Pago.fecha_vencimiento.desc())
        .first()
    )

    # Calcular monto ya pagado en el periodo actual
    monto_acumulado = 0.0
    fecha_venc_actual = None
    if ultimo_pago and ultimo_pago.fecha_vencimiento:
        fecha_venc_actual = ultimo_pago.fecha_vencimiento
        pagos_periodo = (
            db.query(sql_func.sum(Pago.monto))
            .filter(
                Pago.socio_id == pago_data.socio_id,
                Pago.fecha_vencimiento == fecha_venc_actual,
                Pago.estado.in_(["confirmado", "parcial"])
            )
            .scalar()
        )
        monto_acumulado = float(pagos_periodo) if pagos_periodo else 0.0

    nuevo_monto = float(pago_data.monto)
    total_con_nuevo = monto_acumulado + nuevo_monto

    # Determinar si la cuota actual ya estaba completa ANTES de este pago
    cuota_previamente_completa = plan_precio > 0 and monto_acumulado >= plan_precio

    if cuota_previamente_completa and plan:
        # La cuota anterior estaba completa → este pago es para el SIGUIENTE periodo
        import calendar
        base = fecha_venc_actual or date.today()
        m = base.month + plan.meses
        y = base.year
        while m > 12:
            m -= 12
            y += 1
        max_day = calendar.monthrange(y, m)[1]
        nueva_fecha_venc = date(y, m, min(base.day, max_day))
        
        # Evaluar si este pago cubre completamente el nuevo periodo
        estado_pago = "confirmado" if nuevo_monto >= plan_precio else "parcial"
        
        pago = Pago(
            socio_id=pago_data.socio_id,
            monto=Decimal(str(pago_data.monto)),
            fecha_vencimiento=nueva_fecha_venc,
            estado=estado_pago,
            metodo_pago=pago_data.metodo_pago,
            observaciones=pago_data.observaciones,
            sucursal_id=pago_data.sucursal_id,
        )
    else:
        # La cuota NO estaba completa → pago acumulativo al mismo periodo
        fecha_venc_usar = pago_data.fecha_vencimiento or fecha_venc_actual

        # ¿Con este pago se completa la cuota?
        if plan_precio > 0:
            estado_pago = "confirmado" if total_con_nuevo >= plan_precio else "parcial"
        else:
            estado_pago = "confirmado"

        pago = Pago(
            socio_id=pago_data.socio_id,
            monto=Decimal(str(pago_data.monto)),
            fecha_vencimiento=fecha_venc_usar,
            estado=estado_pago,
            metodo_pago=pago_data.metodo_pago,
            observaciones=pago_data.observaciones,
            sucursal_id=pago_data.sucursal_id,
        )

    db.add(pago)
    if socio and socio.estado != "suspendido":
        socio.estado = "activo"
    db.commit()
    db.refresh(pago)
    
    from app.services.socio_service import actualizar_estado_socio
    actualizar_estado_socio(db, pago_data.socio_id)
    
    return pago


def obtener_pagos(
    db: Session,
    socio_id: Optional[int] = None,
    estado: Optional[str] = None,
    metodo_pago: Optional[str] = None,
    search: Optional[str] = None,
    fecha_desde: Optional[date] = None,
    fecha_hasta: Optional[date] = None,
    skip: int = 0,
    limit: int = 100,
) -> list[Pago]:
    query = db.query(Pago)
    if search:
        query = query.join(Socio).filter(
            or_(
                Socio.nombre.ilike(f"{search}%"),
                Socio.apellido.ilike(f"{search}%"),
                Socio.dni.ilike(f"{search}%"),
                Socio.email.ilike(f"{search}%"),
            )
        )
    if socio_id:
        query = query.filter(Pago.socio_id == socio_id)
    if estado:
        query = query.filter(Pago.estado == estado)
    if fecha_desde:
        query = query.filter(Pago.fecha_pago >= fecha_desde)
    if fecha_hasta:
        query = query.filter(Pago.fecha_pago <= fecha_hasta)
    if metodo_pago:
        query = query.filter(Pago.metodo_pago == metodo_pago)
    return query.order_by(Pago.fecha_pago.desc()).offset(skip).limit(limit).all()


def obtener_cuotas_pendientes(db: Session) -> list[dict]:
    """
    Retorna una lista de cuotas pendientes auto-generadas para socios
    que tienen deuda (vencido) o pago parcial.
    Cada entrada incluye la info del socio, plan, monto faltante, etc.
    """
    from app.services.socio_service import obtener_estado_cuotas
    estado_cuotas = obtener_estado_cuotas(db)

    pendientes = []
    for c in estado_cuotas:
        # Solo incluir socios con plan y deuda pendiente
        if c.get("plan_precio", 0) > 0 and c.get("monto_faltante", 0) > 0 and c.get("estado_socio") == 'inactivo':
            pendientes.append({
                "socio_id": c["id"],
                "socio_nombre": f"{c['nombre']} {c['apellido']}",
                "socio_dni": c["dni"],
                "plan_nombre": c.get("plan_nombre", ""),
                "plan_precio": c.get("plan_precio", 0),
                "plan_meses": c.get("plan_meses"),
                "monto_pagado": c.get("monto_pagado", 0),
                "monto_faltante": c.get("monto_faltante", 0),
                "porcentaje_pagado": c.get("porcentaje_pagado", 0),
                "fecha_vencimiento": c.get("fecha_vencimiento_actual"),
                "estado_cuota": c.get("estado_cuota", "vencido"),
            })

    # Ordenar: primero los vencidos, luego por monto faltante descendente
    order = {"vencido": 0, "en_deuda": 0, "pago_incompleto": 1, "por_vencer": 2, "al_dia": 3}
    pendientes.sort(key=lambda x: (order.get(x["estado_cuota"], 4), -x["monto_faltante"]))

    return pendientes


def obtener_pago(db: Session, pago_id: int) -> Pago | None:
    return db.query(Pago).filter(Pago.id == pago_id).first()


def actualizar_pago(db: Session, pago_id: int, data: PagoUpdate) -> Pago | None:
    pago = db.query(Pago).filter(Pago.id == pago_id).first()
    if not pago:
        return None
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(pago, key, value)
    db.commit()
    db.refresh(pago)
    
    from app.services.socio_service import actualizar_estado_socio
    actualizar_estado_socio(db, pago.socio_id)
    
    return pago
