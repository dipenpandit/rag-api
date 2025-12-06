from pydantic import BaseModel
from typing import Optional, List, Dict
from datetime import datetime 

class DocumentOut(BaseModel):
    """"Document metadata output schema"""
    filename: str 
    file_path: str 
    total_pages: int 
    total_chunks: int 
    chunking_strategy: str

class ChatMessage(BaseModel):
    """"Chat message schema"""
    message: str

class ChatResponse(BaseModel):
    """"Chat response schema"""
    response: str


class SaveBookingInfo(BaseModel):
    """Booking information extracted from conversation"""
    name: Optional[str] 
    phone: Optional[str]
    email: Optional[str] 
    date: Optional[datetime]

