"""Datos de ejemplo para SpaceBook. Se cargan al iniciar solo si la base está vacía."""
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from . import models, schemas, services
from .database import SessionLocal

ROOMS = [
    ("Sala Aurora", 4, 120.0),
    ("Sala Boreal", 8, 220.0),
    ("Sala Cénit", 12, 350.0),
    ("Sala Delta", 2, 80.0),
    ("Sala Eco", 6, 160.0),
]

CUSTOMERS = [
    ("Nimbus Studio", "hola@nimbus.studio", True),
    ("Laura Pérez", "laura.perez@correo.mx", True),
    ("Carlos Mendoza", "carlos.mendoza@correo.mx", False),
    ("Marina Solís", "marina.solis@correo.mx", False),
    ("Sofía Ramos", "sofia.ramos@correo.mx", False),
]


def _day(offset: int) -> datetime:
    """Fecha a medianoche, `offset` días desde hoy, evitando domingos."""
    d = (datetime.now() + timedelta(days=offset)).replace(hour=0, minute=0, second=0, microsecond=0)
    return d + timedelta(days=1) if d.weekday() == 6 else d


def _book(db, room, customer, offset, hour, hours, attendees):
    day = _day(offset)
    start = day + timedelta(hours=hour)
    return services.create_booking(
        db,
        schemas.BookingCreate(
            room_id=room.id, customer_id=customer.id, start=start, end=start + timedelta(hours=hours), attendees=attendees
        ),
    )


def _to_past(db, booking, days_ago):
    """Mueve una reservación ya creada al pasado (historial)."""
    day = _day(-days_ago)
    length = booking.end - booking.start
    booking.start = day + timedelta(hours=booking.start.hour)
    booking.end = booking.start + length
    booking.created_at = booking.start - timedelta(days=5)
    db.commit()


def seed(db: Session) -> None:
    r = {}
    for name, capacity, rate in ROOMS:
        r[name.split()[-1]] = services.create_room(db, schemas.RoomCreate(name=name, capacity=capacity, hourly_rate=rate))
    services.update_room(db, r["Eco"].id, schemas.RoomUpdate(active=False))  # en remodelación

    c = {}
    for name, email, member in CUSTOMERS:
        c[name.split()[0]] = services.create_customer(db, schemas.CustomerCreate(name=name, email=email, is_member=member))

    # Próximas reservaciones
    _book(db, r["Aurora"], c["Nimbus"], 2, 9, 2, 3)
    _book(db, r["Boreal"], c["Laura"], 2, 10, 2, 6)
    _book(db, r["Cénit"], c["Carlos"], 3, 14, 3, 10)
    _book(db, r["Delta"], c["Marina"], 4, 8, 1, 2)
    _book(db, r["Aurora"], c["Carlos"], 5, 16, 2, 4)
    _book(db, r["Boreal"], c["Nimbus"], 6, 13, 2, 8)
    _book(db, r["Cénit"], c["Laura"], 7, 9, 2, 12)

    # Historial
    _to_past(db, _book(db, r["Aurora"], c["Marina"], 3, 10, 2, 4), days_ago=3)
    _to_past(db, _book(db, r["Boreal"], c["Sofía"], 4, 15, 3, 7), days_ago=10)

    # Cancelada con más de 24 h de anticipación (reembolso total)
    cancelled = _book(db, r["Delta"], c["Sofía"], 9, 11, 2, 2)
    services.cancel_booking(db, cancelled.id)


def seed_if_empty() -> None:
    with SessionLocal() as db:
        if db.query(models.Room).count() == 0 and db.query(models.Customer).count() == 0:
            seed(db)
