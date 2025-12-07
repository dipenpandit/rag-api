from fastapi import APIRouter, Depends
from app.services.rag import RetrievalAgent
from app.schemas import ChatMessage, ChatResponse
from app.db import database
from sqlalchemy.orm import Session

router = APIRouter(prefix="/conversation", tags=["Conversation"])

@router.post("/chat", response_model=ChatResponse)
def conversation(query: ChatMessage, db: Session = Depends(database.get_db)) -> ChatResponse:
    rag_service = RetrievalAgent(db=db)
    config = {"configurable": {"thread_id": "abc123"}}
    response = rag_service.search(query.query, config=config)
    return ChatResponse(response=response)