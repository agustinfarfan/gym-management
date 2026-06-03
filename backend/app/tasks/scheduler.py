from apscheduler.schedulers.background import BackgroundScheduler
import logging
from app.database import SessionLocal
from app.services.socio_service import sincronizar_estados_y_notificar

logger = logging.getLogger(__name__)

def job_sincronizar_estados():
    logger.info("Iniciando tarea programada: Sincronización de estados y notificaciones")
    db = SessionLocal()
    try:
        sincronizar_estados_y_notificar(db)
    except Exception as e:
        logger.error(f"Error en tarea programada: {e}")
    finally:
        db.close()
    logger.info("Tarea programada finalizada")

def start_scheduler():
    scheduler = BackgroundScheduler()
    # Para probar rápidamente, esto correrá una vez al levantar y luego todos los días a la medianoche.
    # scheduler.add_job(job_sincronizar_estados, 'interval', minutes=1)
    
    # Se ejecuta todos los días a las 00:00 (Medianoche)
    scheduler.add_job(job_sincronizar_estados, 'cron', hour=0, minute=0)
    
    scheduler.start()
    logger.info("APScheduler iniciado con éxito")
    
    # Llamamos a la sincronización en el arranque para asegurar que los estados están correctos desde el primer momento
    job_sincronizar_estados()
