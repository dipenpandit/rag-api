from qdrant_client import QdrantClient, models 
from qdrant_client.models import Distance, PointStruct, VectorParams
from app.vector_store.embeddings import get_cached_embeddings, get_embedding_size 
from app.config import settings
import uuid

# Generate embedding
def generate_embedding(text):
    emb_model = get_cached_embeddings()
    return emb_model.encode(text).tolist()


# Setup Qdrant Client
def get_qdrant_client() -> QdrantClient:
    return QdrantClient(
        url="http://localhost:6333",
    )


# Use this function to create the actual qdrant client object
def create_collection(client=None) -> QdrantClient:
    client = client or get_qdrant_client()
    try:
        client.get_collection(settings.collection_name)
    except Exception:
        client.create_collection(
            collection_name = settings.collection_name,
            vectors_config = VectorParams(
                size=get_embedding_size(),
                distance=Distance.COSINE
            )
        )
    return client 


# Create points
def create_points(chunk_id: uuid.UUID, embedding, metadata) -> PointStruct:
    return PointStruct(
        id = str(chunk_id), 
        vector=embedding, 
        payload=metadata
    )


# Upsert points
def upsert_points(points, client=None) -> None:
    client = client or get_qdrant_client()
    
    # Upsert the points
    client.upsert(
        collection_name=settings.collection_name, 
        points=points,
        wait=True
    )





