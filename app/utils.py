from fastapi import HTTPException, status, File
from pathlib import Path
from .config import settings
from app.db.models import Document, Chunk
from sqlalchemy.orm import Session
import uuid

upload_dir = Path(settings.upload_folder)
upload_dir.mkdir(parents=True, exist_ok=True)

# Save uploaded file and return file path
async def save_file(file):
    file_extension = Path(file.filename).suffix.lower()
    if file_extension not in [".pdf", ".txt"]:
          raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only .pdf or .txt")

    # 1. Define file path to save file
    file_path = upload_dir / file.filename

    # 2. Read the file asynchronously 
    file_bytes = await file.read()

    # 3. Save the file
    with open(file_path, "wb") as buffer:
            buffer.write(file_bytes)
    return file_path


# Save document metadata
def save_document_metadata(doc_id: uuid.UUID,
                           filename: str,
                           file_path: str,
                           total_pages: int,
                           total_chunks: int,
                           chunking_strategy: str,
                           db: Session):
    document = Document(
        id=doc_id,
        filename=filename,
        file_path=str(file_path),
        total_pages=total_pages,
        total_chunks=total_chunks,
        chunking_strategy=chunking_strategy
        # upload_timestamp will be auto-filled by DB (NOW())
    )
    db.add(document)
    db.commit()
    db.refresh(document)
    return document


# Save chunking metadata
def save_chunks_metadata(chunk_id: uuid.UUID,
                         doc_id: uuid.UUID,
                         chunk_index: int,
                         page_number: int,
                         page_content: str,
                         vector_id: str,
                         metadata_json: dict,
                         db: Session):
      chunk = Chunk(
            id=chunk_id, 
            document_id=doc_id,
            chunk_index=chunk_index, 
            page_number=page_number,
            page_content=page_content,
            vector_id=vector_id,
            metadata_json=metadata_json
      )
      db.add(chunk)
      db.commit()
      db.refresh(chunk)
      return chunk


      