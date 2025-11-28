from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings): 
    # you don't need alias if your python attribue matches the env variable name
    database: str
    database_user: str
    database_password: str
    qdrant_url: str 
    google_api_key: str
    batch_size : int = 500
    collection_name: str = "my_collection"
    upload_folder: str = "uploads"
    redis_host: str 
    redis_port: int
    redis_db: str
    model_name: str = "gemini-2.0-flash"

    
    # Define config class
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8"
    )


settings = Settings()