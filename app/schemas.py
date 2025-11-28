from pydantic import BaseModel
from typing import Optional, List, Dict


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
    session_id: Optional[str] = None

class ChatResponse(BaseModel):
    """"Chat response schema"""
    response: str
    session_id: str
    booking_saved: bool = False

    
class BookingInfo(BaseModel):
    """Booking information extracted from conversation"""
    name: Optional[str] 
    phone: Optional[str]
    email: Optional[str] 
    is_complete: bool 


class ConversationState(BaseModel):
    """State for multi-turn conversation"""
    session_id: str
    messages: List[Dict[str, str]]
    booking_info: Optional[BookingInfo] = None
    intent: Optional[str] = None  # 'query', 'booking', etc.