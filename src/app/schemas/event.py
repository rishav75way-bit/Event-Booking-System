from pydantic import BaseModel
from typing import Optional
class EventCreateRequest(BaseModel):
    title: str
    description: str
    location: str
    event_date: str
    total_seats: int
    price: float = 0.0
class EventUpdateRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    location: Optional[str] = None
    event_date: Optional[str] = None
    price: Optional[float] = None
class EventResponse(BaseModel):
    id: int
    title: str
    description: str
    location: str
    event_date: str
    total_seats: int
    available_seats: int
    price: float
    organizer_id: int
class EventDetailResponse(BaseModel):
    id: int
    title: str
    description: str
    location: str
    event_date: str
    total_seats: int
    available_seats: int
    price: float
    organizer_id: int
    total_bookings: int = 0
    total_revenue: float = 0.0
class SeatAvailabilityResponse(BaseModel):
    event_id: int
    total_seats: int
    available_seats: int
    booked_seats: list[int] = []
