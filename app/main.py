from fastapi import FastAPI

from . import models  # noqa: F401  (registra las tablas)
from .database import Base, engine
from .routers import bookings, customers, rooms

Base.metadata.create_all(bind=engine)

app = FastAPI(title="SpaceBook", description="Reservación de salas de un espacio de coworking", version="1.0.0")
app.include_router(rooms)
app.include_router(customers)
app.include_router(bookings)


@app.get("/health", tags=["meta"])
def health():
    return {"status": "ok"}
