from fastapi import APIRouter, File, UploadFile, status
from typing import Literal
from app.utils import save_file, save_document_metadata, save_chunks_metadata
from app.vector_store.data_loader import get_docs, recursive_chunking, token_chunking
from app.vector_store.vector_service import generate_embedding, create_points, create_collection, upsert_points
import uuid

router = APIRouter()

@router.post("/data_ingestion/")
async def upload_file(file: UploadFile = File(...),
                chunking: Literal["recursive", "token"] = "recursive",
                status_code=status.HTTP_201_CREATED):

        # Let's save our file and get the file path
        file_path = await save_file(file)     

        # 1. Get Documents      
        docs = get_docs(file_path)

        # 2. Split data into chunks based on   selected strategy
        if chunking == "recursive":
                chunks = recursive_chunking(docs)
        elif chunking == "token":
                chunks = token_chunking(docs)
        
        # 3. Create document record
        doc_id = uuid.uuid4()
        total_pages = chunks[0].get("metadata", {}).get("total_pages")  # prevent error when total pages isn't available
        save_document_metadata(doc_id, file.filename, file_path, total_pages, len(chunks), chunking)

        # 4. Create chunk record for all the chunks
        points=[]
        for idx, chunk in enumerate(chunks):
                chunk_id = uuid.uuid4()
                embedding = generate_embedding(chunk["page_content"])
                point = create_points(chunk_id, embedding, chunk["metadata"])
                points.append(point)

        client = create_collection()
        upsert_points(points, client)

        