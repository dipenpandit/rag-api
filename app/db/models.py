from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, text
from sqlalchemy.orm import declarative_base, relationship
import datetime as dt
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
                index=True)
    filename = Column(String, nullable=False) 
    file_path = Column(String, nullable=False)
    upload_timestamp = Column(DateTime, default=dt.datetime.now(dt.timezone.utc))
    total_pages = Column(Integer)
    total_chunks = Column(Integer, nullable=False)
    chunking_strategy = Column(String, nullable=False, index=True)

# 2. Chunk Metadata ORM model
class Chunk(Base):
    __tablename__ = "chunks"

    id = Column(UUID(as_uuid=True),
                primary_key=True,
                default=uuid.uuid4)
    document_id = Column(UUID(as_uuid=True),
                         ForeignKey("documents.id", ondelete="CASCADE"),
                         nullable=False)
    chunk_index = Column(Integer, nullable=False, index=True)
    page_number = Column(Integer, nullable=False, index=True)
    page_content = Column(Text, nullable=False)
    vector_id = Column(String, nullable=False, index=True)
    metadata_json = Column("metadata", JSONB)

# 3. Bookings ORM model
class BookingInfo(Base):
    __tablename__ = "bookings"

    id = Column(UUID(as_uuid=True),
                primary_key=True,
                default=uuid.uuid4)
    name = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    email = Column(String, nullable=True)
    date = Column(DateTime, nullable=True)
    booking_timestamp = Column(DateTime, default=dt.datetime.now(dt.timezone.utc))