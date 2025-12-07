from langchain.agents import create_agent 
from langchain_openai import ChatOpenAI
from app.config import settings
from .memory import get_checkpointer
from app.vector_store.vector_service import get_qdrant_client, generate_embedding
from langchain.tools import tool
from app.schemas import SaveBookingInfo
import uuid
from typing import Dict
from app.db.models import BookingInfo
from sqlalchemy.orm import Session
from app.db import database

class RetrievalAgent:
    def __init__(self, model_name:str = settings.model_name):
        # Initialize the language model
        self.llm = ChatOpenAI(
            model=model_name,
            temperature=0,
            max_retries=2
        )
        
        # Define tools insilde the constructor to access self.llm 
        @tool("check_booking_intent")  # tool name
        def check_booking_intent(user_message:str) -> Dict:
            """Check if the user wants to make a booking based on their message. Return 'booking' or 'query'."""
            booking_keywords = [
                'book', 'booking', 'reserve', 'reservation', 'appointment',
                'schedule'
            ]

            message_lower = user_message.lower()
            for keyword in booking_keywords:
                if keyword in message_lower:
                    return {"intent": "booking", "message": user_message}
                
            return {"intent": "query", "message": user_message}
        

        @tool("search_documents") 
        def search_documents(intent: Dict) -> str:
            """Search through documents to answer questions. Use this when user asks questions about the content."""
            if intent.get("intent") == "query":
                query = intent.get("message")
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
                serialized = "\n".join(context)
                return serialized

        @tool("extract_booking_info")  # tool name
        def extract_booking_info(intent: dict) -> SaveBookingInfo:
            """Check if the user intent. If it is bookingExtract the name, phone number, and email from the provided string using llm.
            Then return a structured Output as SaveBookingInfo object having the extracted details."""
            if intent.get("intent") == "booking":
                booking_details = intent.get("message")
                model_with_structure = self.llm.with_structured_output(SaveBookingInfo)
                booking_info = model_with_structure.invoke(booking_details)
                return booking_info
            else: 
                return None
            
        @tool("save_booking")  
        def save_booking(booking_info: SaveBookingInfo) -> str:
            """Save the booking information to the database or any storage system."""
            if booking_info:
                new_booking = BookingInfo(booking_info.model_dump())
                db: Session = database.get_db_session()
                db.add(new_booking)
                db.commit()
                return f"Booking saved successfully for {booking_info.name} on {booking_info.date}."
            else:
                return "No booking information to save."
    
        self.user_id = uuid.uuid4()
   
        self.checkpointer = get_checkpointer()
        self.prompt = """You are a helpful AI assistant with access to document search capabilities and booking functionality.
            You have access to four tools to facilitate your tasks.
            IMPORTANT: Your responsibilities are:
            1. Answer questions using the search_documents tool when users ask about content
            2. Detect booking intent using check_booking_intent tool which returns 'booking' or 'query'
            3. If user's intent is 'booking', ask for name, phone, email, and date. And collect booking details using tool extract_booking_info
            4. Then save the booking details obtained from extract_booking_info in SaveBookingInfo object.
            5. Store the booking infomrmation using save_booking tool in the database.
            5. Remember context from previous messages in the conversation
            
            When collecting booking information:
            - Ask for name, phone number, email, and date of booking at once.
            - Use the extract_booking_info tool to extract structured information.
            - Finally, use the save_booking tool to save the extracted information.
             
             Always use the tools available to you before responding."""
        self.tools = [check_booking_intent, search_documents, extract_booking_info, save_booking]
        self.agent = create_agent(
            model = self.llm, 
            tools = self.tools, 
            system_prompt=self.prompt,
            checkpointer=self.checkpointer,
        )
    
    def search(self, query: str) -> str:
        """Process the user query using the retrieval agent."""
        response = self.agent.stream(
            {"input": query, "user_id": str(self.user_id)},
            {"configurable": {"thread_id": uuid.uuid4()}},
            stream_mode=["messages"]
        )
        return response

        









        