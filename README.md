# Event Booking & Management System

A high-performance, secure backend for managing events, ticket bookings, and real-time validation using FastAPI and SQLModel.

## 🚀 Features

- **Robust Authentication**: JWT-based Auth with Role-Based Access Control (Admin, Organizer, User).
- **Event Management**: Create, update, and track events with dynamic seat availability.
- **Seat Booking System**: Secure seat reservation with duplicate preventions.
- **Visual QR Tickets**: Generates secure, scan-ready QR codes for every booking.
- **Ticket Validation**: Instant verification endpoint for gatekeepers to validate entry.
- **Simple Notifications**: Background notification system for booking confirmations.
- **Database Migrations**: Managed via Alembic for seamless schema updates.

## 🛠️ Tech Stack

- **Framework**: [FastAPI](https://fastapi.tiangolo.com/)
- **Database**: [PostgreSQL](https://www.postgresql.org/)
- **ORM**: [SQLModel](https://sqlmodel.tiangolo.com/) (Pydantic + SQLAlchemy)
- **Security**: Passlib (Bcrypt) & PyJWT
- **Utilities**: Python-QRcode, FastAPI-Mail (Simple notifications)

## 📋 Installation

1. **Clone & Setup Environment**
   ```bash
   git clone <repository-url>
   cd "Event Booking System/backend"
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Configuration**
   Create a `.env` file in the root:
   ```env
   DATABASE_URL=postgresql+psycopg://user:pass@localhost:5432/dbname
   JWT_SECRET_KEY=your-super-secret-key
   ```

3. **Run Migrations**
   ```bash
   alembic upgrade head
   ```

4. **Start the Server**
   ```bash
   uvicorn src.app.main:app --reload
   ```

## 📡 API Reference

### Authentication
- `POST /auth/register` - Register a new user/organizer.
- `POST /auth/login` - Authenticate and receive a JWT token.

### Events
- `GET /events` - List all upcoming events.
- `POST /events` - Create a new event (Organizer/Admin only).
- `GET /events/{id}/seats` - Check specific seat availability.

### Bookings
- `POST /bookings` - Reserve a seat for an event.
- `GET /bookings/me` - View your personal ticket history.
- `GET /bookings/{id}/qrcode` - Retrieve the visual QR code ticket.
- `DELETE /bookings/{id}` - Cancel an existing booking.

### Validation (Gatekeeper)
- `POST /bookings/validate` - Scans ticket token and returns event/user details.

## ✉️ Notifications
The system includes a simple background utility for sending confirmation alerts via Console/Email upon successful booking.

## 🔐 Security
- Passwords are never stored in plain text (Bcrypt hashing).
- QR Codes contain encrypted JWT tokens to prevent tampering.
- Endpoint protection ensures users only access their own data.
