"""Lógica de negocio de SpaceBook."""
from datetime import datetime, time, timezone

from fastapi import HTTPException
from sqlalchemy.orm import Session

from . import models, schemas

OPEN_HOUR = 8
CLOSE_HOUR = 20
MIN_HOURS = 1
MAX_HOURS = 4
LONG_BOOKING_HOURS = 3
LONG_BOOKING_DISCOUNT = 0.10
MEMBER_DISCOUNT = 0.15
MAX_ACTIVE_NON_MEMBER = 2
FULL_REFUND_HOURS = 24


def now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


# ------------------------------------------------------------------ salas
def create_room(db: Session, data: schemas.RoomCreate) -> models.Room:
    if data.capacity < 1:
        raise HTTPException(422, "La capacidad debe ser de al menos 1 persona")
    if data.hourly_rate <= 0:
        raise HTTPException(422, "La tarifa por hora debe ser mayor a cero")
    if db.query(models.Room).filter_by(name=data.name).first():
        raise HTTPException(409, "Ya existe una sala con ese nombre")
    room = models.Room(**data.model_dump())
    db.add(room)
    db.commit()
    db.refresh(room)
    return room


def get_room(db: Session, room_id: int) -> models.Room:
    room = db.get(models.Room, room_id)
    if not room:
        raise HTTPException(404, "Sala no encontrada")
    return room


def update_room(db: Session, room_id: int, data: schemas.RoomUpdate) -> models.Room:
    room = get_room(db, room_id)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(room, field, value)
    db.commit()
    db.refresh(room)
    return room


def delete_room(db: Session, room_id: int) -> None:
    room = get_room(db, room_id)
    pending = (
        db.query(models.Booking)
        .filter(models.Booking.room_id == room_id, models.Booking.status == "CONFIRMADA", models.Booking.start > now())
        .count()
    )
    if pending:
        raise HTTPException(409, "No se puede eliminar una sala con reservaciones futuras")
    db.delete(room)
    db.commit()


# --------------------------------------------------------------- clientes
def create_customer(db: Session, data: schemas.CustomerCreate) -> models.Customer:
    if "@" not in data.email:
        raise HTTPException(422, "Correo inválido")
    if db.query(models.Customer).filter_by(email=data.email).first():
        raise HTTPException(409, "Ya existe un cliente con ese correo")
    customer = models.Customer(**data.model_dump())
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return customer


def get_customer(db: Session, customer_id: int) -> models.Customer:
    customer = db.get(models.Customer, customer_id)
    if not customer:
        raise HTTPException(404, "Cliente no encontrado")
    return customer


def update_customer(db: Session, customer_id: int, data: schemas.CustomerUpdate) -> models.Customer:
    customer = get_customer(db, customer_id)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(customer, field, value)
    db.commit()
    db.refresh(customer)
    return customer


def delete_customer(db: Session, customer_id: int) -> None:
    customer = get_customer(db, customer_id)
    pending = (
        db.query(models.Booking)
        .filter(
            models.Booking.customer_id == customer_id,
            models.Booking.status == "CONFIRMADA",
            models.Booking.start > now(),
        )
        .count()
    )
    if pending:
        raise HTTPException(409, "No se puede eliminar un cliente con reservaciones futuras")
    db.delete(customer)
    db.commit()


# ----------------------------------------------------------- reservaciones
def _validate_slot(start: datetime, end: datetime) -> float:
    """Valida horario y duración; devuelve las horas reservadas."""
    if end <= start:
        raise HTTPException(422, "La hora de fin debe ser posterior a la de inicio")
    if start.date() != end.date():
        raise HTTPException(422, "La reservación debe iniciar y terminar el mismo día")
    if start.minute or end.minute:
        raise HTTPException(422, "Las reservaciones deben iniciar y terminar en horas en punto")
    if start.hour < OPEN_HOUR or end > datetime.combine(end.date(), time(CLOSE_HOUR)):
        raise HTTPException(422, "Horario de operación: 08:00 a 20:00")
    hours = (end - start).total_seconds() / 3600
    if hours < MIN_HOURS or hours > MAX_HOURS:
        raise HTTPException(422, "La duración debe estar entre 1 y 4 horas")
    return hours


def _price(room: models.Room, customer: models.Customer, hours: float) -> float:
    total = room.hourly_rate * hours
    if customer.is_member:
        total *= 1 - MEMBER_DISCOUNT
    elif hours >= LONG_BOOKING_HOURS:
        total *= 1 - LONG_BOOKING_DISCOUNT
    return round(total, 2)


def create_booking(db: Session, data: schemas.BookingCreate) -> models.Booking:
    room = get_room(db, data.room_id)
    customer = get_customer(db, data.customer_id)

    if not room.active:
        raise HTTPException(409, "La sala no está disponible para reservar")
    if data.start <= now():
        raise HTTPException(422, "La reservación debe ser en una fecha futura")
    hours = _validate_slot(data.start, data.end)
    if data.attendees < 1 or data.attendees > room.capacity:
        raise HTTPException(422, "El número de asistentes excede la capacidad de la sala")

    if not customer.is_member:
        count = db.query(models.Booking).filter_by(customer_id=customer.id, status="CONFIRMADA").count()
        if count >= MAX_ACTIVE_NON_MEMBER:
            raise HTTPException(409, "Los clientes sin membresía solo pueden tener 2 reservaciones activas")

    clash = (
        db.query(models.Booking)
        .filter_by(room_id=room.id, status="CONFIRMADA", start=data.start)
        .first()
    )
    if clash:
        raise HTTPException(409, "La sala ya está reservada en ese horario")

    booking = models.Booking(
        room_id=room.id,
        customer_id=customer.id,
        start=data.start,
        end=data.end,
        attendees=data.attendees,
        total_price=_price(room, customer, hours),
        created_at=now(),
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking


def get_booking(db: Session, booking_id: int) -> models.Booking:
    booking = db.get(models.Booking, booking_id)
    if not booking:
        raise HTTPException(404, "Reservación no encontrada")
    return booking


def update_booking(db: Session, booking_id: int, data: schemas.BookingUpdate) -> models.Booking:
    booking = get_booking(db, booking_id)
    if booking.status != "CONFIRMADA":
        raise HTTPException(409, "Solo se pueden modificar reservaciones confirmadas")
    start = data.start or booking.start
    end = data.end or booking.end
    _validate_slot(start, end)
    attendees = data.attendees if data.attendees is not None else booking.attendees
    if attendees < 1 or attendees > get_room(db, booking.room_id).capacity:
        raise HTTPException(422, "El número de asistentes excede la capacidad de la sala")
    booking.start, booking.end, booking.attendees = start, end, attendees
    db.commit()
    db.refresh(booking)
    return booking


def cancel_booking(db: Session, booking_id: int) -> models.Booking:
    booking = get_booking(db, booking_id)
    if booking.status != "CONFIRMADA":
        raise HTTPException(409, "La reservación ya no está confirmada")
    hours_before = (booking.start - now()).total_seconds() / 3600
    if hours_before >= FULL_REFUND_HOURS:
        booking.refund_amount = booking.total_price
    else:
        booking.refund_amount = 0.0
    booking.status = "CANCELADA"
    db.commit()
    db.refresh(booking)
    return booking
