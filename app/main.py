from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from .database import engine, Base
from .routers import logs, alerts, stats

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Mini SIEM")

# Include routers
app.include_router(logs.router)
app.include_router(alerts.router)
app.include_router(stats.router)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def read_index():
    return FileResponse('static/index.html')
