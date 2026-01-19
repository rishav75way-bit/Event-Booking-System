from fastapi import FastAPI
from sqlmodel import SQLModel
from src.app.db.session import engine
from src.app.api.routes import auth, events, bookings
app = FastAPI(title="Event Booking System")
@app.on_event("startup")
def on_startup():
    SQLModel.metadata.create_all(engine)
app.include_router(auth.router)
app.include_router(events.router)
app.include_router(bookings.router)
