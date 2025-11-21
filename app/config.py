from pydantic_settings import BaseSettings 
from pydantic import Field

class Settings(BaseSettings): 
    # you don't need alias if your python attribue matches the env variable name
    qdrant_url: str 
    batch_size : int = 500
    collection_name: str = "my_collection"
    upload_folder: str = "uploads"

    class Config:
        env_file = ".env"

settings = Settings()