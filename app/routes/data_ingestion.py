from fastapi import APIRouter, File, UploadFile, status, Depends
from typing import Literal
from sqlalchemy.orm import Session
from app.utils import save_file, save_document_metadata, save_chunks_metadata
from app.vector_store.data_loader import get_docs, recursive_chunking, token_chunking
from app.vector_store.vector_service import generate_embedding, create_points, create_collection, upsert_points
from .. db import database
import uuid
from .. import schemas

router = APIRouter(prefix="/data_ingestion", tags=["Data Ingestion"])

@router.post("/upload", response_model=schemas.DocumentOut, status_code=status.HTTP_201_CREATED)
async def upload_file(file: UploadFile = File(...),
                      chunking: Literal["recursive", "token"] = "recursive", 
                      db: Session = Depends(database.get_db)):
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
        total_pages = chunks[0].metadata.get("total_pages", None)  # prevent error when total pages isn't available
        doc = save_document_metadata(doc_id=doc_id,
                                     filename=file.filename,
                                     file_path=file_path,
                                     total_pages=total_pages,
                                     total_chunks=len(chunks),
                                     chunking_strategy=chunking,
                                     db=db)

        # 4. Create chunk record for all the chunks
        points=[]
        for idx, chunk in enumerate(chunks):
                chunk_id = uuid.uuid4() 
                embedding = generate_embedding(chunk.page_content)
                point = create_points(chunk_id, embedding, {"page_content": chunk.page_content, "metadata": chunk.metadata})
                save_chunks_metadata(chunk_id=chunk_id,
                                     doc_id=doc_id,
                                     chunk_index=idx,
                                     page_number=chunk.metadata.get("page"),
                                     page_content=chunk.page_content,
                                     vector_id=str(chunk_id),
                                     metadata_json=chunk.metadata,
                                     db=db)
                points.append(point)

        client = create_collection()
        upsert_points(points, client)

        # # 5. Create metadata record    
        return doc