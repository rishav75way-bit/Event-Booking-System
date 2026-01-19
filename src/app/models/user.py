from enum import Enum
from sqlmodel import SQLModel, Field
from typing import Optional
class UserRole(str, Enum):
    ORGANIZER = "ORGANIZER"
    USER = "USER"
class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(index=True, unique=True)
    hashed_password: str
    role: UserRole = Field(default=UserRole.USER)
