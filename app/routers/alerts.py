from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .. import models, schemas, database

router = APIRouter(
    prefix="/api/alerts",
    tags=["alerts"]
)

@router.get("/", response_model=list[schemas.AlertResponse])
def get_alerts(skip: int = 0, limit: int = 50, db: Session = Depends(database.get_db)):
    alerts = db.query(models.Alert).order_by(models.Alert.timestamp.desc()).offset(skip).limit(limit).all()
    return alerts
