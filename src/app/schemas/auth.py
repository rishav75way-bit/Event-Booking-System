from pydantic import BaseModel, field_validator
import re
from src.app.models.user import UserRole
EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
class RegisterRequest(BaseModel):
    email: str
    password: str
    role: UserRole
    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        if not EMAIL_REGEX.match(v):
            raise ValueError("Invalid email address")
        return v.lower()
class LoginRequest(BaseModel):
    email: str
    password: str
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
class MeResponse(BaseModel):
    id: int
    email: str
    role: UserRole
