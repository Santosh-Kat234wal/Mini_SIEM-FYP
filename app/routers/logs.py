from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from .. import models, schemas, database
from ..services.normalizer import normalizer
from ..services.engine import correlation_engine # We will define this next

router = APIRouter(
    prefix="/api/logs",
    tags=["logs"]
)

def process_log(log_id: int):
    # Background task to run correlation engine
    db = database.SessionLocal()
    try:
        log = db.query(models.Log).filter(models.Log.id == log_id).first()
        if log:
            correlation_engine.analyze(log, db)
    finally:
        db.close()

@router.post("/", response_model=schemas.LogResponse)
def ingest_log(log: schemas.LogCreate, background_tasks: BackgroundTasks, db: Session = Depends(database.get_db)):
    normalized = normalizer.normalize(log.log_type, log.raw_content)
    
    db_log = models.Log(
        source_ip=log.source_ip,
        log_type=log.log_type,
        raw_content=log.raw_content,
        level=log.level,
        normalized_data=normalized
    )
    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    
    # Trigger correlation engine in background
    background_tasks.add_task(process_log, db_log.id)
    
    return db_log

@router.get("/", response_model=list[schemas.LogResponse])
def get_logs(skip: int = 0, limit: int = 100, db: Session = Depends(database.get_db)):
    logs = db.query(models.Log).order_by(models.Log.timestamp.desc()).offset(skip).limit(limit).all()
    return logs
