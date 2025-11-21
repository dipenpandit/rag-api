from pydantic import BaseModel, EmailStr, field_validator
import re

class Booking(BaseModel):
    name: str
    email: EmailStr
    date: str  # YYYY-MM-DD
    time: str  # HH:MM

    @field_validator("date")
    def validate_date(cls, v: str) -> str:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", v):
            raise ValueError("Date must be in YYYY-MM-DD format")
        return v

    @field_validator("time")
    def validate_time(cls, v: str) -> str:
        if not re.fullmatch(r"\d{2}:\d{2}", v):
            raise ValueError("Time must be in HH:MM format")
        return v