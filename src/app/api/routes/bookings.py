from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
import json
from fastapi.responses import StreamingResponse
from sqlmodel import Session, select
from datetime import datetime
from src.app.db.session import get_session
from src.app.models.booking import Booking, BookingStatus
from src.app.models.event import Event
from src.app.models.user import User, UserRole
from src.app.schemas.booking import (
    BookingCreateRequest,
    BookingResponse,
    BookingDetailResponse,
    TicketValidateRequest,
    TicketValidateResponse,
)
from src.app.api.routes.auth import require_role, get_current_user
from src.app.core.security import create_ticket_token, decode_token
from src.app.core.utils.qr import generate_qr_code
from src.app.core.utils.notifier import send_simple_notification
router = APIRouter(prefix="/bookings", tags=["Bookings"])
@router.post("", response_model=BookingResponse)
def create_booking(
    data: BookingCreateRequest,
    background_tasks: BackgroundTasks,
    user: User = Depends(require_role(UserRole.USER)),
    session: Session = Depends(get_session),
):
    existing = session.exec(
        select(Booking).where(
            Booking.user_id == user.id,
            Booking.event_id == data.event_id,
            Booking.booking_status == BookingStatus.CONFIRMED
        )
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="You already have a confirmed booking for this event")
    event = session.exec(select(Event).where(Event.id == data.event_id)).first()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    if event.available_seats <= 0:
        raise HTTPException(status_code=400, detail="No seats available")
    if data.seat_number:
        if data.seat_number < 1 or data.seat_number > event.total_seats:
            raise HTTPException(
                status_code=400,
                detail=f"Seat number must be between 1 and {event.total_seats}"
            )
        existing_seat = session.exec(
            select(Booking).where(
                Booking.event_id == data.event_id,
                Booking.seat_number == data.seat_number,
                Booking.booking_status == BookingStatus.CONFIRMED
            )
        ).first()
        if existing_seat:
            raise HTTPException(status_code=400, detail=f"Seat {data.seat_number} is already booked")
    event.available_seats -= 1
    session.add(event)
    booking = Booking(
        user_id=user.id,
        event_id=event.id,
        seat_number=data.seat_number,
        ticket_token="",
        is_used=False,
        booking_status=BookingStatus.CONFIRMED,
    )
    session.add(booking)
    session.commit()
    session.refresh(booking)
    booking.ticket_token = create_ticket_token(booking.id, user.id, event.id)
    session.add(booking)
    session.commit()
    session.refresh(booking)
    print(f"[NOTIFY] Booking confirmed for {user.email} (booking_id={booking.id}, seat={data.seat_number or 'N/A'})")
    subject = f"Booking Confirmed: {event.title}"
    body = f"Hello! Your booking for {event.title} is confirmed. Seat: {booking.seat_number or 'N/A'}. Date: {event.event_date}."
    background_tasks.add_task(send_simple_notification, user.email, subject, body)
    return BookingResponse(
        id=booking.id,
        user_id=booking.user_id,
        event_id=booking.event_id,
        seat_number=booking.seat_number,
        ticket_token=booking.ticket_token,
        is_used=booking.is_used,
        booking_status=booking.booking_status.value,
        booked_at=booking.booked_at,
    )
@router.get("/me", response_model=list[BookingDetailResponse])
def my_bookings(
    user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    bookings = session.exec(select(Booking).where(Booking.user_id == user.id)).all()
    result = []
    for b in bookings:
        event = session.get(Event, b.event_id)
        if event:
            result.append(BookingDetailResponse(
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
            ))
    return result
@router.get("/{booking_id}", response_model=BookingDetailResponse)
def get_booking(
    booking_id: int,
    user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    booking = session.get(Booking, booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    if booking.user_id != user.id:
        raise HTTPException(status_code=403, detail="You don't own this booking")
    event = session.get(Event, booking.event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    return BookingDetailResponse(
        id=booking.id,
        user_id=booking.user_id,
        event_id=booking.event_id,
        seat_number=booking.seat_number,
        ticket_token=booking.ticket_token,
        is_used=booking.is_used,
        booking_status=booking.booking_status.value,
        booked_at=booking.booked_at,
        cancelled_at=booking.cancelled_at,
        event_title=event.title,
        event_date=event.event_date,
        event_location=event.location,
        event_price=event.price,
    )
@router.get("/{booking_id}/qrcode")
def get_booking_qrcode(
    booking_id: int,
    user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    booking = session.get(Booking, booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    if booking.user_id != user.id:
        raise HTTPException(status_code=403, detail="You don't own this booking")
    event = session.get(Event, booking.event_id)
    ticket_text = (
        f"🎟️ OFFICIAL EVENT TICKET 🎟️\n"
        f"---------------------------\n"
        f"EVENT: {event.title if event else 'N/A'}\n"
        f"DATE:  {event.event_date if event else 'N/A'}\n"
        f"LOC:   {event.location if event else 'N/A'}\n"
        f"SEAT:  {booking.seat_number if booking.seat_number else 'N/A'}\n"
        f"---------------------------\n"
        f"VALIDATION ID:\n"
        f"{booking.ticket_token}"
    )
    qr_img = generate_qr_code(ticket_text)
    return StreamingResponse(qr_img, media_type="image/png")
@router.delete("/{booking_id}")
def cancel_booking(
    booking_id: int,
    user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    booking = session.get(Booking, booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    if booking.user_id != user.id:
        raise HTTPException(status_code=403, detail="You don't own this booking")
    if booking.booking_status == BookingStatus.CANCELLED:
        raise HTTPException(status_code=400, detail="Booking is already cancelled")
    if booking.is_used:
        raise HTTPException(status_code=400, detail="Cannot cancel a used ticket")
    booking.booking_status = BookingStatus.CANCELLED
    booking.cancelled_at = datetime.utcnow()
    session.add(booking)
    event = session.get(Event, booking.event_id)
    if event:
        event.available_seats += 1
        session.add(event)
    session.commit()
    print(f"[NOTIFY] Booking cancelled (booking_id={booking_id}, seat={booking.seat_number or 'N/A'})")
    return {"message": "Booking cancelled successfully"}
@router.post("/validate", response_model=TicketValidateResponse)
def validate_ticket(
    data: TicketValidateRequest,
    session: Session = Depends(get_session),
):
    token_to_verify = data.ticket_token
    if "VALIDATION ID:" in token_to_verify:
        token_to_verify = token_to_verify.split("VALIDATION ID:")[-1].strip()
    try:
        payload = decode_token(token_to_verify)
    except Exception:
        return TicketValidateResponse(valid=False, message="Invalid ticket token")
    if payload.get("type") != "ticket":
        return TicketValidateResponse(valid=False, message="Not a ticket token")
    booking_id = payload.get("booking_id")
    if not booking_id:
        return TicketValidateResponse(valid=False, message="Invalid ticket payload")
    booking = session.get(Booking, int(booking_id))
    if not booking:
        return TicketValidateResponse(valid=False, message="Booking not found")
    event = session.get(Event, booking.event_id)
    user = session.get(User, booking.user_id)
    if booking.booking_status == BookingStatus.CANCELLED:
        return TicketValidateResponse(
            valid=False,
            message="Booking has been cancelled",
            user_email=user.email if user else None,
            event_title=event.title if event else None,
            seat_number=booking.seat_number
        )
    if booking.is_used:
        return TicketValidateResponse(
            valid=False,
            message="Ticket already used",
            user_email=user.email if user else None,
            event_title=event.title if event else None,
            seat_number=booking.seat_number
        )
    booking.is_used = True
    session.add(booking)
    session.commit()
    session.refresh(booking)
    return TicketValidateResponse(
        valid=True,
        message="Ticket valid",
        user_email=user.email if user else None,
        event_title=event.title if event else None,
        seat_number=booking.seat_number
    )
