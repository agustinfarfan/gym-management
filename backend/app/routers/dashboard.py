from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from typing import Optional
from datetime import datetime, date, timedelta
from app.utils.dependencies import get_db, get_current_user
from app.models.pago import Pago
from app.models.socio import Socio
from app.models.rutina import Rutina
from app.models.clase import Clase
from app.models.socio_clase import SocioClase
from app.models.plan import Plan

router = APIRouter()

@router.get("/kpis")
def get_kpis(
    sucursal_id: Optional[int] = None,
    periodo: Optional[str] = "mensual",
    db: Session = Depends(get_db), 
    current_user = Depends(get_current_user)
):
    hoy = date.today()
    
    # Determinar el intervalo de días para el período
    dias_periodo = 30
    if periodo == "bimestral":
        dias_periodo = 60
    elif periodo == "trimestral":
        dias_periodo = 90
    elif periodo == "semestral":
        dias_periodo = 180
    elif periodo == "anual":
        dias_periodo = 365
    
    fecha_inicio = hoy - timedelta(days=dias_periodo)
    fecha_inicio_anterior = fecha_inicio - timedelta(days=dias_periodo)

    # Filtrado base
    socios_query = db.query(Socio)
    pagos_query = db.query(Pago).join(Socio)

    if sucursal_id:
        socios_query = socios_query.filter(Socio.sucursal_id == sucursal_id)
        pagos_query = pagos_query.filter(Socio.sucursal_id == sucursal_id)

    if current_user.rol == "entrenador":
        socios_vinculados = db.query(Socio.id)\
            .outerjoin(SocioClase, Socio.id == SocioClase.socio_id)\
            .outerjoin(Clase, SocioClase.clase_id == Clase.id)\
            .outerjoin(Rutina, Rutina.socio_id == Socio.id)\
            .filter(
                (Clase.profesor_id == current_user.id) | (Rutina.entrenador_id == current_user.id)
            ).subquery()
        socios_query = socios_query.filter(Socio.id.in_(socios_vinculados))
        pagos_query = pagos_query.filter(Pago.socio_id.in_(socios_vinculados))

    # --- KPIs ---
    
    # 1. Total Socios (Activos)
    total_socios = socios_query.filter(Socio.estado == "activo").count()

    # 2. Aumento Facturación %
    ingresos_periodo = pagos_query.filter(
        Pago.estado == "confirmado",
        Pago.fecha_pago >= fecha_inicio,
        Pago.fecha_pago <= hoy
    ).with_entities(func.sum(Pago.monto)).scalar() or 0

    # Periodo anterior
    ingresos_periodo_anterior = pagos_query.filter(
        Pago.estado == "confirmado",
        Pago.fecha_pago >= fecha_inicio_anterior,
        Pago.fecha_pago < fecha_inicio
    ).with_entities(func.sum(Pago.monto)).scalar() or 0

    aumento_fact = 0
    if ingresos_periodo_anterior > 0:
        aumento_fact = ((ingresos_periodo - ingresos_periodo_anterior) / ingresos_periodo_anterior) * 100
    elif ingresos_periodo > 0:
        aumento_fact = 100.0

    # 3. Crecimiento Neto Socios del Período
    socios_nuevos = socios_query.filter(
        Socio.fecha_inicio >= fecha_inicio,
        Socio.fecha_inicio <= hoy
    ).count()
    # Para el MVP, asumiremos Bajas como inactivos dados de baja este mes. 
    # Como no guardamos fecha_baja simple en Socio, usaremos solo nuevos como crecimiento o estimaremos 0 bajas.
    crec_neto = socios_nuevos 

    # 4. Cuotas Impagas y Tasa de Morosidad
    # Bug fixed: Using Capital letters matching DB logic ("Vencida", "En Deuda")
    cuotas_impagas = socios_query.filter(Socio.estado_cuenta.in_(["Vencida", "En Deuda"])).count()
    cuotas_en_deuda = socios_query.filter(Socio.estado_cuenta.in_(["En Deuda"])).count()
    cantidad_total_socios = socios_query.count()
    tasa_morosidad = (cuotas_en_deuda / cantidad_total_socios * 100) if cantidad_total_socios > 0 else 0

    # 5. MRR Esperado (Suma del precio del plan de todos los socios activos)
    socios_activos_con_plan = socios_query.join(Plan, isouter=True).filter(Socio.estado == "activo").all()
    mrr_esperado = sum(float(s.plan.precio) for s in socios_activos_con_plan if s.plan)

    # 6. Cuota Promedio
    cuota_promedio = (mrr_esperado / len([s for s in socios_activos_con_plan if s.plan])) if socios_activos_con_plan and any(s.plan for s in socios_activos_con_plan) else 0

    # 7. Life time value (LTV)
    # LTV = Promedio Histórico de ingresos por socio (Ingresos Totales / Total de Socios Históricos)
    ingresos_totales_historicos = pagos_query.filter(Pago.estado == "confirmado").with_entities(func.sum(Pago.monto)).scalar() or 0
    total_historico_socios = socios_query.count()
    ltv = (ingresos_totales_historicos / total_historico_socios) if total_historico_socios > 0 else 0

    return {
        "aumento_fact": round(aumento_fact, 1),
        "crec_neto_socios": crec_neto,
        "total_socios": total_socios,
        "ltv": float(ltv),
        "cuota_promedio": float(cuota_promedio),
        "cuotas_impagas": cuotas_impagas,
        "tasa_morosidad": round(tasa_morosidad, 1),
        "mrr_esperado": float(mrr_esperado)
    }

@router.get("/charts")
def get_charts(
    sucursal_id: Optional[int] = None,
    periodo: Optional[str] = "mensual",
    db: Session = Depends(get_db), 
    current_user = Depends(get_current_user)
):
    # Filtrado base
    socios_query = db.query(Socio)
    pagos_query = db.query(Pago).join(Socio)

    if sucursal_id:
        socios_query = socios_query.filter(Socio.sucursal_id == sucursal_id)
        pagos_query = pagos_query.filter(Socio.sucursal_id == sucursal_id)

    if current_user.rol == "entrenador":
        socios_vinculados = db.query(Socio.id)\
            .outerjoin(SocioClase, Socio.id == SocioClase.socio_id)\
            .outerjoin(Clase, SocioClase.clase_id == Clase.id)\
            .outerjoin(Rutina, Rutina.socio_id == Socio.id)\
            .filter(
                (Clase.profesor_id == current_user.id) | (Rutina.entrenador_id == current_user.id)
            ).subquery()
        socios_query = socios_query.filter(Socio.id.in_(socios_vinculados))
        pagos_query = pagos_query.filter(Pago.socio_id.in_(socios_vinculados))

    # 1. Estado Cuota de los Socios (Al día, Vencida, En Deuda, Pago Incompleto, Por vencer)
    # Nota: Los estados exactos vienen de socio.estado_cuenta
    estados = socios_query.with_entities(Socio.estado_cuenta, func.count(Socio.id)).group_by(Socio.estado_cuenta).all()
    estado_cuotas = []
    
    # Order we want to show
    target_order = ["Al día", "Vencida", "En Deuda", "Pago Incompleto", "Por vencer"]
    estado_dict = {e[0]: e[1] for e in estados if e[0]}
    
    for state in target_order:
        estado_cuotas.append({
            "name": state,
            "count": estado_dict.get(state, 0)
        })

    # 2. Facturación Evolución y Socios (Activos vs Nuevos)
    hoy = date.today()
    if periodo == "mensual":
        fecha_inicio = hoy - timedelta(days=30)
        agrupacion = "dia"
    elif periodo == "bimestral":
        fecha_inicio = hoy - timedelta(days=60)
        agrupacion = "dia"
    elif periodo == "trimestral":
        fecha_inicio = (hoy - timedelta(days=90)).replace(day=1)
        agrupacion = "mes"
    elif periodo == "semestral":
        fecha_inicio = (hoy - timedelta(days=180)).replace(day=1)
        agrupacion = "mes"
    else: # anual o por defecto
        fecha_inicio = (hoy - timedelta(days=365)).replace(day=1)
        agrupacion = "mes"

    pagos = pagos_query.filter(Pago.fecha_pago >= fecha_inicio, Pago.estado == "confirmado").all()
    socios = socios_query.filter(Socio.fecha_inicio >= fecha_inicio).all()
    
    facturacion_por_grupo = {}
    nuevos_por_grupo = {}
    
    for p in pagos:
        if not p.fecha_pago: continue
        f = datetime.strptime(p.fecha_pago[:10], "%Y-%m-%d").date() if isinstance(p.fecha_pago, str) else p.fecha_pago
        mk = f.strftime("%d/%m") if agrupacion == "dia" else f.strftime("%Y-%m")
        facturacion_por_grupo[mk] = facturacion_por_grupo.get(mk, 0) + float(p.monto)
        
    for s in socios:
        if not s.fecha_inicio: continue
        f = datetime.strptime(str(s.fecha_inicio)[:10], "%Y-%m-%d").date() if isinstance(s.fecha_inicio, str) else (s.fecha_inicio.date() if hasattr(s.fecha_inicio, 'date') else s.fecha_inicio)
        mk = f.strftime("%d/%m") if agrupacion == "dia" else f.strftime("%Y-%m")
        nuevos_por_grupo[mk] = nuevos_por_grupo.get(mk, 0) + 1

    claves_str = []
    curr = fecha_inicio
    if agrupacion == "dia":
        while curr <= hoy:
            claves_str.append(curr.strftime("%d/%m"))
            curr += timedelta(days=1)
    else:
        curr = curr.replace(day=1)
        while curr <= hoy:
            claves_str.append(curr.strftime("%Y-%m"))
            curr = (curr + timedelta(days=32)).replace(day=1)
            
    socios_evolucion = []
    facturacion_evolucion = []
    
    base_activos = socios_query.filter(Socio.fecha_inicio < fecha_inicio).count()
    acumulado_activos = base_activos

    for m in claves_str:
        fact = facturacion_por_grupo.get(m, 0)
        nuevos = nuevos_por_grupo.get(m, 0)
        acumulado_activos += nuevos
        
        facturacion_evolucion.append({
            "mes": m,
            "total": fact / 1000000
        })
        
        socios_evolucion.append({
            "mes": m,
            "activos": acumulado_activos,
            "nuevos": nuevos
        })

    return {
        "estado_cuotas": estado_cuotas,
        "facturacion_evolucion": facturacion_evolucion,
        "socios_evolucion": socios_evolucion
    }
