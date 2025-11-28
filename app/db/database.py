from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from ..config import settings

# Define database url: <dialect>://<username>:<password>@<host>:<port>/<database_name>
SQLALCHEMY_DATABASE_URL = f"postgresql://{settings.database_user}:{settings.database_password}@localhost:5432/{settings.database}"

engine = create_engine(SQLALCHEMY_DATABASE_URL) 

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close() # always close your db
