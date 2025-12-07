from pydantic import BaseModel, ConfigDict
from typing import Optional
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
    query: str

class ChatResponse(BaseModel):
    """"Chat response schema"""
    response: str

class SearchInput(BaseModel):
    """Input schema for document search"""
    intent: str
    message: str


class SaveBookingInfo(BaseModel):
    """Booking information extracted from conversation"""
    name: Optional[str] 
    phone: Optional[str]
    email: Optional[str] 
    date: Optional[datetime]
    
    model_config = ConfigDict(from_attributes=True)


