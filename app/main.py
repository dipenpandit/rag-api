from fastapi import FastAPI
from app.routes import data_ingestion, conversation
from app.db.models import Base
from app.db.database import engine

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(data_ingestion.router)
app.include_router(conversation.router)
