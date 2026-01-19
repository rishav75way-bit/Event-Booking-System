from typing import Optional
from datetime import datetime
from enum import Enum
from sqlmodel import SQLModel, Field
class BookingStatus(str, Enum):
    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"
class Booking(SQLModel, table=True):
    __tablename__ = "booking"
    __table_args__ = {"extend_existing": True}
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(index=True)
    event_id: int = Field(index=True)
    seat_number: Optional[int] = Field(default=None)
    ticket_token: str
    is_used: bool = Field(default=False)
    booking_status: BookingStatus = Field(default=BookingStatus.CONFIRMED)
    booked_at: datetime = Field(default_factory=datetime.utcnow)
    cancelled_at: Optional[datetime] = Field(default=None)
