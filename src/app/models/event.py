from typing import Optional
from sqlmodel import SQLModel, Field
class Event(SQLModel, table=True):
    __tablename__ = "event"
    __table_args__ = {"extend_existing": True}
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    description: str
    location: str
    event_date: str
    total_seats: int
    available_seats: int
    price: float = Field(default=0.0)
    organizer_id: int = Field(index=True)
