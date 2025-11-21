from sqlalchemy import Column, Integer, String, ForeignKey, TIMESTAMP, Text, text
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
import uuid

# Create a Base class for our models
Base = declarative_base()

# Define ORM models
# 1. Documents ORM model
class Document(Base):
    __tablename__ = "documents"

    id = Column(UUID(as_uuid=True),
                primary_key=True,
                default=uuid.uuid4)
    filename = Column(String, index=True) 
    file_path = Column(String) 
    upload_timestamp = Column(TIMESTAMP(timezone=True),
                              nullable=False,
                              server_default=text('NOW()'))
    total_pages = Column(Integer, nullable=False)
    total_chunks = Column(Integer, nullable=False)
    chunking_strategy = Column(String, nullable=False)

# 2. Chunk Metadata ORM model
class Chunk(Base):
    __tablename__ = "chunks"

    id = Column(UUID(as_uuid=True),
                primary_key=True,
                default=uuid.uuid4)
    document_id = Column(UUID(as_uuid=True),
                         ForeignKey("documents.id", ondelete="CASCADE"),
                         nullable=False)
    chunk_index = Column(Integer, nullable=False)
    page_number = Column(Integer, nullable=False)
    page_content = Column(Text, nullable=False)
    vector_id = Column(String, nullable=False)
    metadata_json = Column("metadata", JSONB, nullable=False)