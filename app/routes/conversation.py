from fastapi import APIRouter

router = APIRouter

@router.post("/conversation")
def conversation(query: str) -> str:
    from app.services.rag import RetrievalAgentService

    rag_service = RetrievalAgentService()
    response = rag_service.search(query)
    return response