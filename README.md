# RAG API
A rag-api with two api endpoints: 
1. `/data_ingestion/upload` endpoint to ingest data into a vector database (Qdrant) and metadata in a relational database (PostgreSQL).
2. `/conversation/chat/` endpoint to chat with the ingested data or make an appointment or booking.

## System Architecture
<img src="./assets/system_arch.jpg" alt="System Workflow" width="1000" />

## System Flow
### Document Ingestion:
- User uploads PDF/text documents
- System creates document objects and splits into chunks
- SBERT generates embeddings for each chunk
- Embeddings and metadata stored in Qdrant
- Chunk metadata indexed in PostgreSQL

#### Document Ingestion Demo
![App Demo](./assets/ingestion.gif)
--
### Query Processing:
- User submits a document query or booking request
- Agent analyzes query intent
- For document queries: performs similarity search in Qdrant
- For bookings: extracts information and saves to PostgreSQL
- Agent uses GPT-4o-mini with conversation history from Redis
- Returns results or confirmation to user

#### Document Query Demo
![App Demo](./assets/chat%20doc.gif)

#### Booking Query Demo
![App Demo](./assets/booking.gif)


## Tech Stack
- API Framework: FastAPI
- Vector Store: Qdrant (Docker)
- SQL Database: PostgreSQL
- Embeddings: SBERT (all-MiniLM-L6-v2)
- LLM Model: GPT-4o-mini
- Agent Framework: LangChain
- Short-term Memory: Redis Checkpointer

## Running the Project
1. Clone the Repository
```bash
    git clone https://github.com/dipenpandit/rag-api.git
    cd rag-api
```

2. Create a Virtual Environment and Install Dependencies
```bash
    python -m venv venv
    source venv/bin/activate  # On Windows use `venv\Scripts\activate`
    pip install uv            # for faster package installation
    uv pip install -r requirements.txt
```

3. Set Up Environment Variables
Create a `.env` file in the root directory and add the following environment variables:
```env
    qdrant_url=http://localhost:6333
    database_user=your_db_user
    openrouter_api_key=your_openrouter_api_key
    openrouter_url=https://openrouter.ai/api/v1
    database_password=your_db_password
    database=your_database_name
    redis_host=127.0.0.1
    redis_port=6379
```
4. Start Qdrant and Redis in Docker. PostgreSQL using pgAdmin or any other method.
```bash
    docker pull qdrant/qdrant
    docker run -d -p 6333:6333 --name qdrant_container_name qdrant/qdrant

    docker pull redis:latest
    docker run -d -p 6379:6379 --name redis_container_name redis:latest
```

5. Run the FastAPI Application
```bash
    uvicorn app.main:app --reload
```
