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
    mes: Optional[str] = None, # Formato YYYY-MM
    db: Session = Depends(get_db), 
    current_user = Depends(get_current_user)
):
    hoy = date.today()
    if mes:
        try:
            target_date = datetime.strptime(mes, "%Y-%m").date()
            primer_dia_mes = target_date
        except ValueError:
            primer_dia_mes = hoy.replace(day=1)
    else:
        primer_dia_mes = hoy.replace(day=1)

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

    # 2. Aumento Facturación MoM %
    # Mes actual (usando primer_dia_mes)
    siguiente_mes = (primer_dia_mes + timedelta(days=32)).replace(day=1)
    ingresos_mes = pagos_query.filter(
        Pago.estado == "confirmado",
        Pago.fecha_pago >= primer_dia_mes,
        Pago.fecha_pago < siguiente_mes
    ).with_entities(func.sum(Pago.monto)).scalar() or 0

    # Mes anterior
    mes_anterior_inicio = (primer_dia_mes - timedelta(days=1)).replace(day=1)
    ingresos_mes_anterior = pagos_query.filter(
        Pago.estado == "confirmado",
        Pago.fecha_pago >= mes_anterior_inicio,
        Pago.fecha_pago < primer_dia_mes
    ).with_entities(func.sum(Pago.monto)).scalar() or 0

    aumento_fact_mom = 0
    if ingresos_mes_anterior > 0:
        aumento_fact_mom = ((ingresos_mes - ingresos_mes_anterior) / ingresos_mes_anterior) * 100
    elif ingresos_mes > 0:
        aumento_fact_mom = 100.0

    # 3. Crecimiento Neto Socios del Mes (Altas - Bajas simuladas)
    # Altas en este mes
    socios_nuevos = socios_query.filter(
        Socio.fecha_inicio >= primer_dia_mes,
        Socio.fecha_inicio < siguiente_mes
    ).count()
    # Para el MVP, asumiremos Bajas como inactivos dados de baja este mes. 
    # Como no guardamos fecha_baja simple en Socio, usaremos solo nuevos como crecimiento o estimaremos 0 bajas.
    crec_neto = socios_nuevos 

    # 4. Cuotas Impagas y Tasa de Morosidad
    # Bug fixed: Using Capital letters matching DB logic ("Vencida", "En Deuda")
    cuotas_impagas = socios_query.filter(Socio.estado_cuenta.in_(["Vencida", "En Deuda"])).count()
    tasa_morosidad = (cuotas_impagas / total_socios * 100) if total_socios > 0 else 0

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
        "aumento_fact_mom": round(aumento_fact_mom, 1),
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
    mes: Optional[str] = None,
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

    # 2. Facturación Evolución (Últimos 12 meses) y Socios (Activos vs Nuevos)
    hoy = date.today()
    if mes:
        try:
            target_date = datetime.strptime(mes, "%Y-%m").date()
            hoy = target_date.replace(day=28)
        except ValueError:
            pass

    hace_12_meses = (hoy.replace(day=1) - timedelta(days=1)).replace(day=1) - timedelta(days=330)
    hace_12_meses = hace_12_meses.replace(day=1)

    pagos = pagos_query.filter(Pago.fecha_pago >= hace_12_meses, Pago.estado == "confirmado").all()
    
    # Socios nuevos históricos (por fecha_inicio)
    socios = socios_query.filter(Socio.fecha_inicio >= hace_12_meses).all()
    
    # Diccionarios de agregación por mes
    facturacion_por_mes = {}
    nuevos_por_mes = {}
    
    for p in pagos:
        if not p.fecha_pago: continue
        f = datetime.strptime(p.fecha_pago[:10], "%Y-%m-%d").date() if isinstance(p.fecha_pago, str) else p.fecha_pago
        mk = f.strftime("%Y-%m")
        facturacion_por_mes[mk] = facturacion_por_mes.get(mk, 0) + float(p.monto)
        
    for s in socios:
        if not s.fecha_inicio: continue
        f = datetime.strptime(str(s.fecha_inicio)[:10], "%Y-%m-%d").date() if isinstance(s.fecha_inicio, str) else (s.fecha_inicio.date() if hasattr(s.fecha_inicio, 'date') else s.fecha_inicio)
        mk = f.strftime("%Y-%m")
        nuevos_por_mes[mk] = nuevos_por_mes.get(mk, 0) + 1

    # Generar array de los últimos 12 meses ordenados
    meses_str = []
    curr = hace_12_meses
    for _ in range(13):
        if curr > hoy: break
        meses_str.append(curr.strftime("%Y-%m"))
        # Avanzar al siguiente mes
        curr = (curr + timedelta(days=32)).replace(day=1)
        
    socios_evolucion = []
    facturacion_evolucion = []
    
    # Simulamos "Socios Activos" acumulativos (sumando nuevos cada mes + base inicial falsa para MVP o contando total hasta esa fecha)
    # Como es un prototipo, aproximaremos acumulando los nuevos para dar el gráfico visual de PowerBI.
    base_activos = socios_query.filter(Socio.fecha_inicio < hace_12_meses).count()
    acumulado_activos = base_activos

    for m in meses_str:
        fact = facturacion_por_mes.get(m, 0)
        nuevos = nuevos_por_mes.get(m, 0)
        acumulado_activos += nuevos
        
        facturacion_evolucion.append({
            "mes": m,
            "total": fact / 1000000 # Formato en millones para PowerBI ej "0,13 mill"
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
