from app.vector_store.vector_service import get_qdrant_client, generate_embedding
from langchain.tools import tool

@tool 
def search_documents(query: str):
    """Search through documents to answer questions. Use this when user asks questions about the content."""

    # Fetch the qdrant client
    client = get_qdrant_client()

    # Get search results
    results = client.search(
        collection_name="documents",
        query_vector=generate_embedding(query),
        limit=5,
        with_payload=True
    )

    if not results:
        return "No relevant information found."
    
    context=[]
    for idx, result in enumerate(results):
        payload = result.payload
        page_content = payload.page_content
        page_number = payload.metadata.get("page", "N/A")
        score = result.score

        context.append(f"[Result {idx}] (Score: {score:.3f}, Page: {page_number}\n{page_content}\n")

    return "\n".join(context)


@tool
def check_booking_intent(user_message:str):
    """Check if the user wants to make a booking based on their message. Return 'booking' or 'query'."""
    booking_keywords = [
        'book', 'booking', 'reserve', 'reservation', 'appointment',
        'schedule'
    ]

    message_lower = user_message.lower()

    for keyword in booking_keywords:
        if keyword in message_lower:
            return "booking"
        
    return "query"

