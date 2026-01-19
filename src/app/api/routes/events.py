from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from src.app.db.session import get_session
from src.app.models.event import Event
from src.app.models.booking import Booking, BookingStatus
from src.app.models.user import User, UserRole
from src.app.schemas.event import (
    EventCreateRequest,
    EventUpdateRequest,
    EventResponse,
    EventDetailResponse,
    SeatAvailabilityResponse,
)
from src.app.schemas.booking import BookingDetailResponse
from src.app.api.routes.auth import require_role, get_current_user
router = APIRouter(prefix="/events", tags=["Events"])
@router.get("", response_model=list[EventResponse])
def list_events(session: Session = Depends(get_session)):
    """List all events (public endpoint)"""
    events = session.exec(select(Event)).all()
    return [EventResponse(**e.model_dump()) for e in events]
@router.get("/my", response_model=list[EventDetailResponse])
def get_my_events(
    organizer: User = Depends(require_role(UserRole.ORGANIZER)),
    session: Session = Depends(get_session),
):
    """Get all events created by the current organizer"""
    events = session.exec(select(Event).where(Event.organizer_id == organizer.id)).all()
    result = []
    for event in events:
        bookings = session.exec(
            select(Booking).where(
                Booking.event_id == event.id,
                Booking.booking_status == BookingStatus.CONFIRMED
            )
        ).all()
        result.append(EventDetailResponse(
            **event.model_dump(),
            total_bookings=len(bookings),
            total_revenue=len(bookings) * event.price
        ))
    return result
@router.get("/{event_id}", response_model=EventDetailResponse)
def get_event(event_id: int, session: Session = Depends(get_session)):
    """Get event details by ID (public endpoint)"""
    event = session.get(Event, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    bookings = session.exec(
        select(Booking).where(
            Booking.event_id == event.id,
            Booking.booking_status == BookingStatus.CONFIRMED
        )
    ).all()
    return EventDetailResponse(
        **event.model_dump(),
        total_bookings=len(bookings),
        total_revenue=len(bookings) * event.price
    )
@router.get("/{event_id}/seats", response_model=SeatAvailabilityResponse)
def get_seat_availability(event_id: int, session: Session = Depends(get_session)):
    """Get seat availability for an event (public endpoint)"""
    event = session.get(Event, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    bookings = session.exec(
        select(Booking).where(
            Booking.event_id == event_id,
            Booking.booking_status == BookingStatus.CONFIRMED,
            Booking.seat_number.isnot(None)
        )
    ).all()
    booked_seats = [b.seat_number for b in bookings if b.seat_number]
    return SeatAvailabilityResponse(
        event_id=event.id,
        total_seats=event.total_seats,
        available_seats=event.available_seats,
        booked_seats=booked_seats
    )
@router.post("", response_model=EventResponse)
def create_event(
    data: EventCreateRequest,
    organizer: User = Depends(require_role(UserRole.ORGANIZER)),
    session: Session = Depends(get_session),
):
    """Create a new event (organizer only)"""
    if data.total_seats <= 0:
        raise HTTPException(status_code=400, detail="total_seats must be > 0")
    event = Event(
        title=data.title,
        description=data.description,
        location=data.location,
        event_date=data.event_date,
        total_seats=data.total_seats,
        available_seats=data.total_seats,
        price=data.price,
        organizer_id=organizer.id,
    )
    session.add(event)
    session.commit()
    session.refresh(event)
    return EventResponse(**event.model_dump())
@router.put("/{event_id}", response_model=EventResponse)
def update_event(
    event_id: int,
    data: EventUpdateRequest,
    organizer: User = Depends(require_role(UserRole.ORGANIZER)),
    session: Session = Depends(get_session),
):
    """Update an event (organizer only, must own the event)"""
    event = session.get(Event, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    if event.organizer_id != organizer.id:
        raise HTTPException(status_code=403, detail="You don't own this event")
    if data.title is not None:
        event.title = data.title
    if data.description is not None:
        event.description = data.description
    if data.location is not None:
        event.location = data.location
    if data.event_date is not None:
        event.event_date = data.event_date
    if data.price is not None:
        event.price = data.price
    session.add(event)
    session.commit()
    session.refresh(event)
    return EventResponse(**event.model_dump())
@router.delete("/{event_id}")
def delete_event(
    event_id: int,
    organizer: User = Depends(require_role(UserRole.ORGANIZER)),
    session: Session = Depends(get_session),
):
    """Delete an event (organizer only, must own the event)"""
    event = session.get(Event, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    if event.organizer_id != organizer.id:
        raise HTTPException(status_code=403, detail="You don't own this event")
    confirmed_bookings = session.exec(
        select(Booking).where(
            Booking.event_id == event_id,
            Booking.booking_status == BookingStatus.CONFIRMED
        )
    ).first()
    if confirmed_bookings:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete event with confirmed bookings. Cancel all bookings first."
        )
    session.delete(event)
    session.commit()
    return {"message": "Event deleted successfully"}
@router.get("/{event_id}/bookings", response_model=list[BookingDetailResponse])
def get_event_bookings(
    event_id: int,
    organizer: User = Depends(require_role(UserRole.ORGANIZER)),
    session: Session = Depends(get_session),
):
    """Get all bookings for an event (organizer only, must own the event)"""
    event = session.get(Event, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    if event.organizer_id != organizer.id:
        raise HTTPException(status_code=403, detail="You don't own this event")
    bookings = session.exec(select(Booking).where(Booking.event_id == event_id)).all()
    return [
        BookingDetailResponse(
            id=b.id,
            user_id=b.user_id,
            event_id=b.event_id,
            seat_number=b.seat_number,
            ticket_token=b.ticket_token,
            is_used=b.is_used,
            booking_status=b.booking_status.value,
            booked_at=b.booked_at,
            cancelled_at=b.cancelled_at,
            event_title=event.title,
            event_date=event.event_date,
            event_location=event.location,
            event_price=event.price,
        )
        for b in bookings
    ]
