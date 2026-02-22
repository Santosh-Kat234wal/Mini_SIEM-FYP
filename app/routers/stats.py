from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from .. import models, database

router = APIRouter(
    prefix="/api/stats",
    tags=["stats"]
)

@router.get("/summary")
def get_stats(db: Session = Depends(database.get_db)):
    total_logs = db.query(func.count(models.Log.id)).scalar()
    total_alerts = db.query(func.count(models.Alert.id)).scalar()
    
    # Logs by level
    logs_by_level = db.query(models.Log.level, func.count(models.Log.id)).group_by(models.Log.level).all()
    
    # Alerts by severity
    alerts_by_severity = db.query(models.Alert.severity, func.count(models.Alert.id)).group_by(models.Alert.severity).all()

    return {
        "total_logs": total_logs,
        "total_alerts": total_alerts,
        "logs_by_level": dict(logs_by_level),
        "alerts_by_severity": dict(alerts_by_severity)
    }
