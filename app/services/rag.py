from langchain.agents import create_agent 
from langchain_google_genai import GoogleGenAI
from app.config import settings
from .memory import get_redis_client
from .tools import search_documents, check_booking_intent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

class RetrievalAgent:
    def __init__(self, model_name:str = settings.model_name):
        self.llm = GoogleGenAI(
            model=model_name,
            temperature=0,
            max_retries=2
        )
        self.redis_client = get_redis_client()
        self.tools = [search_documents, check_booking_intent]

        # System prompt 
        self.prompt = ChatPromptTemplate([
            ("system", """You are a helpful AI assistant with access to document search capabilities and booking functionality.
             Your responsibilities are:
             1. Answer questions using the search_documents tool when users ask about content
             2. Detect booking intent using check_booking_intent tool
             3. If user wants to make a booking, collect: name, phone, and email
             4. Be conversational and helpful
             5. Remember context from previous messages in the conversation
             
             When collecting booking information:
             - Ask for missing information one field at a time
             - Be polite and natural
             - Confirm all details before finalizing
             
             Always use the tools available to you before responding."""),
             MessagesPlaceholder(variable_name="chat_history"),
             ("human", "{query}")
        ])


        