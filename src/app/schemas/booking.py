from pydantic import BaseModel
from typing import Optional
from datetime import datetime
class BookingCreateRequest(BaseModel):
    event_id: int
    seat_number: Optional[int] = None
class BookingResponse(BaseModel):
    id: int
    user_id: int
    event_id: int
    seat_number: Optional[int] = None
    ticket_token: str
    is_used: bool
    booking_status: str
    booked_at: datetime
class BookingDetailResponse(BaseModel):
    id: int
    user_id: int
    event_id: int
    seat_number: Optional[int] = None
    ticket_token: str
    is_used: bool
    booking_status: str
    booked_at: datetime
    cancelled_at: Optional[datetime] = None
    event_title: str
    event_date: str
    event_location: str
    event_price: float
class TicketValidateRequest(BaseModel):
    ticket_token: str
class TicketValidateResponse(BaseModel):
    valid: bool
    message: str
    user_email: Optional[str] = None
    event_title: Optional[str] = None
    seat_number: Optional[int] = None
