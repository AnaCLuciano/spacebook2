from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class RoomCreate(BaseModel):
    name: str
    capacity: int
    hourly_rate: float


class RoomUpdate(BaseModel):
    name: Optional[str] = None
    capacity: Optional[int] = None
    hourly_rate: Optional[float] = None
    active: Optional[bool] = None


class RoomOut(RoomCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    active: bool


class CustomerCreate(BaseModel):
    name: str
    email: str
    is_member: bool = False


class CustomerUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    is_member: Optional[bool] = None


class CustomerOut(CustomerCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


class BookingCreate(BaseModel):
    room_id: int
    customer_id: int
    start: datetime
    end: datetime
    attendees: int


class BookingUpdate(BaseModel):
    start: Optional[datetime] = None
    end: Optional[datetime] = None
    attendees: Optional[int] = None


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    room_id: int
    customer_id: int
    start: datetime
    end: datetime
    attendees: int
    total_price: float
    status: str
    refund_amount: float
    created_at: datetime
