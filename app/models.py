from datetime import datetime

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class Room(Base):
    __tablename__ = "rooms"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(80), unique=True)
    capacity: Mapped[int]
    hourly_rate: Mapped[float]
    active: Mapped[bool] = mapped_column(default=True)


class Customer(Base):
    __tablename__ = "customers"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(120), unique=True)
    is_member: Mapped[bool] = mapped_column(default=False)


class Booking(Base):
    __tablename__ = "bookings"

    id: Mapped[int] = mapped_column(primary_key=True)
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id"))
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"))
    start: Mapped[datetime]
    end: Mapped[datetime]
    attendees: Mapped[int]
    total_price: Mapped[float]
    status: Mapped[str] = mapped_column(String(20), default="CONFIRMADA")
    refund_amount: Mapped[float] = mapped_column(default=0.0)
    created_at: Mapped[datetime]
