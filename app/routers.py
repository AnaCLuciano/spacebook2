from typing import List, Optional

from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from . import models, schemas, services
from .database import get_db

rooms = APIRouter(prefix="/rooms", tags=["rooms"])
customers = APIRouter(prefix="/customers", tags=["customers"])
bookings = APIRouter(prefix="/bookings", tags=["bookings"])


@rooms.post("", response_model=schemas.RoomOut, status_code=201)
def create_room(data: schemas.RoomCreate, db: Session = Depends(get_db)):
    return services.create_room(db, data)


@rooms.get("", response_model=List[schemas.RoomOut])
def list_rooms(db: Session = Depends(get_db)):
    return db.query(models.Room).all()


@rooms.get("/{room_id}", response_model=schemas.RoomOut)
def get_room(room_id: int, db: Session = Depends(get_db)):
    return services.get_room(db, room_id)


@rooms.put("/{room_id}", response_model=schemas.RoomOut)
def update_room(room_id: int, data: schemas.RoomUpdate, db: Session = Depends(get_db)):
    return services.update_room(db, room_id, data)


@rooms.delete("/{room_id}", status_code=204)
def delete_room(room_id: int, db: Session = Depends(get_db)):
    services.delete_room(db, room_id)
    return Response(status_code=204)


@customers.post("", response_model=schemas.CustomerOut, status_code=201)
def create_customer(data: schemas.CustomerCreate, db: Session = Depends(get_db)):
    return services.create_customer(db, data)


@customers.get("", response_model=List[schemas.CustomerOut])
def list_customers(db: Session = Depends(get_db)):
    return db.query(models.Customer).all()


@customers.get("/{customer_id}", response_model=schemas.CustomerOut)
def get_customer(customer_id: int, db: Session = Depends(get_db)):
    return services.get_customer(db, customer_id)


@customers.put("/{customer_id}", response_model=schemas.CustomerOut)
def update_customer(customer_id: int, data: schemas.CustomerUpdate, db: Session = Depends(get_db)):
    return services.update_customer(db, customer_id, data)


@customers.delete("/{customer_id}", status_code=204)
def delete_customer(customer_id: int, db: Session = Depends(get_db)):
    services.delete_customer(db, customer_id)
    return Response(status_code=204)


@bookings.post("", response_model=schemas.BookingOut, status_code=201)
def create_booking(data: schemas.BookingCreate, db: Session = Depends(get_db)):
    return services.create_booking(db, data)


@bookings.get("", response_model=List[schemas.BookingOut])
def list_bookings(room_id: Optional[int] = None, status: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(models.Booking)
    if room_id is not None:
        query = query.filter(models.Booking.room_id == room_id)
    if status is not None:
        query = query.filter(models.Booking.status == status)
    return query.all()


@bookings.get("/{booking_id}", response_model=schemas.BookingOut)
def get_booking(booking_id: int, db: Session = Depends(get_db)):
    return services.get_booking(db, booking_id)


@bookings.put("/{booking_id}", response_model=schemas.BookingOut)
def update_booking(booking_id: int, data: schemas.BookingUpdate, db: Session = Depends(get_db)):
    return services.update_booking(db, booking_id, data)


@bookings.post("/{booking_id}/cancel", response_model=schemas.BookingOut)
def cancel_booking(booking_id: int, db: Session = Depends(get_db)):
    return services.cancel_booking(db, booking_id)
