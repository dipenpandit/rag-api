from langchain.agents import create_agent 
from langchain_openai import ChatOpenAI
from app.config import settings
from .memory import get_checkpointer
from app.vector_store.vector_service import get_qdrant_client, generate_embedding
from langchain.tools import tool
from app.schemas import SaveBookingInfo
import uuid
from app.db.models import BookingInfo
from sqlalchemy.orm import Session
from langchain.messages import HumanMessage
from datetime import datetime

class RetrievalAgent:
    def __init__(self, db: Session, model_name:str = settings.model_name):
        # Initialize the language model
        self.llm = ChatOpenAI(
            base_url=settings.openrouter_url,
            api_key=settings.openrouter_api_key,
            model="gpt-4o-mini", 
        )
        self.db = db

        # Define tools insilde the constructor to access self.llm 
        @tool("search_documents")  
        def search_documents(query: str) -> str:
            """
            Expects a ChatMessage object with message containing the user's question.
            Based on the message, the searches the vector store for relevant document chunks based on the user's question.
            """
            client = get_qdrant_client()

            # Get search results
            results = client.search(
                collection_name=settings.collection_name,
                query_vector=generate_embedding(query),
                limit=5,
                with_payload=True
            )

            if not results:
                return "No relevant information found."
                
            context=[]
            for idx, result in enumerate(results):
                payload = result.payload
                page_content = payload.get("page_content", "")
                page_number = payload.get("metadata").get("page", "N/A")
                score = result.score

                context.append(f"[Result {idx}] (Score: {score:.3f}, Page: {page_number}\n{page_content}\n")
            serialized = "\n".join(context)
            return serialized

        @tool("extract_booking_info", response_format="content")  # tool name
        def extract_booking_info(query: str) -> SaveBookingInfo:
            """
            Expects a ChatMessage object with message containing the user's booking details.
            If the intent is booking, extract structured booking information from the user's message.
            """
            booking_details = query
            model_with_structure = self.llm.with_structured_output(SaveBookingInfo)
            booking_info = model_with_structure.invoke(booking_details)
            return booking_info
            
        @tool("save_booking", args_schema=SaveBookingInfo)  
        def save_booking(name: str, phone: str, email: str, date: datetime) -> str:
            """Expects a SaveBookingInfo object containing structured booking details.
            Saves the booking information into the database."""
            new_booking_info = BookingInfo(
                name=name,
                phone=phone,
                email=email,
                date=date
            )
    
            if new_booking_info:
                self.db.add(new_booking_info)
                self.db.commit()
                return f"Booking saved successfully for {new_booking_info.name} on {new_booking_info.date}."
            else:
                return "No booking information to save."
       
        self.checkpointer = get_checkpointer()
        self.prompt = """You are a helpful AI assistant with document search and booking capabilities.
        Your workflow depends on what the user wants:

        FOR DOCUMENT QUERIES:
        - When users ask questions about information, documents, or general queries that require knowledge retrieval.
        - Use the search_documents tool with their question
        - Provide a helpful answer based on the search results

        FOR BOOKINGS:
        - When users want to book, reserve, or schedule something
        - Ask for ALL required information at once: name, phone number, email, and preferred date
        - Once you have all four pieces of information, use extract_booking_info with the complete details
        - If extraction is successful, immediately use save_booking to store it
        - Confirm the booking details with the user


        IMPORTANT RULES:
        1. Determine the user's intent from their message (booking vs. query)
        2. For queries: use search_documents directly
        3. For bookings: collect ALL info (name, phone, email, date) before using extract_booking_info
        4. Always use save_booking immediately after successful extract_booking_info
        5. For general queries not related to bookings or documents questions, don't use any tools; just answer directly.

        Example booking flow:
        User: "I want to book an appointment"
        You: "I'd be happy to help you book an appointment! Please provide:
        - Your full name
        - Phone number
        - Email address
        - Preferred date"
        User: "John Doe, 555-1234, john@email.com, tomorrow"
        You: [use extract_booking_info] → [use save_booking] → confirm to user"""

        self.tools = [search_documents, extract_booking_info, save_booking]
        self.agent = create_agent(
            model = self.llm, 
            tools = self.tools, 
            system_prompt=self.prompt,
            checkpointer=self.checkpointer,
        )
    
    def search(self, query: str, config: dict) -> str:
        """Process the user query using the retrieval agent."""
        for step in self.agent.stream({"messages": HumanMessage(query)},
                                       config=config,
                                       stream_mode="values"):
            step["messages"][-1].pretty_print()
        response = step["messages"][-1].content
        return response

        









        