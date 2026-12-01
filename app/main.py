from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import os
from .seed import seed_if_empty
from . import models  # noqa: F401  (registra las tablas)
from .database import Base, engine
from .routers import bookings, customers, rooms

Base.metadata.create_all(bind=engine)
if os.getenv("SEED_DEMO_DATA", "true").lower() == "true":
    seed_if_empty()
STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(title="SpaceBook", description="Reservación de salas de un espacio de coworking", version="1.0.0")
app.include_router(rooms)
app.include_router(customers)
app.include_router(bookings)


@app.get("/health", tags=["meta"])
def health():
    return {"status": "ok"}


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(STATIC_DIR / "index.html")
