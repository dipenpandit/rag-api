from fastapi import FastAPI
from app.routes import data_ingestion

app = FastAPI()

@app.get("/")
def root():
    return {"message": "hellow world!"}

# Data Ingestion endpoint
app.include_router(data_ingestion.router)

# # Conversation Endpoint
# app.include_router(conversation.router)

