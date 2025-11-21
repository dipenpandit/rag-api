# db/database.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Define database url: <dialect>://<username>:<password>@<host>:<port>/<database_name>
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(SQLALCHEMY_DATABASE_URL) 

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
