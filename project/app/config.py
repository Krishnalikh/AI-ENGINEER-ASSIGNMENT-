from pydantic import BaseModel
from functools import lru_cache
import os


class Settings(BaseModel):
    supabase_url: str = ""
    supabase_key: str = ""
    api_secret_key: str = "your-secret-key-change-in-production"
    environment: str = "development"
    upload_dir: str = "uploads"
    output_dir: str = "outputs"
    max_file_size: int = 10 * 1024 * 1024

    def __init__(self):
        super().__init__(
            supabase_url=os.getenv("SUPABASE_URL", ""),
            supabase_key=os.getenv("SUPABASE_KEY", ""),
            api_secret_key=os.getenv("API_SECRET_KEY", "your-secret-key-change-in-production"),
            environment=os.getenv("ENVIRONMENT", "development"),
            upload_dir=os.getenv("UPLOAD_DIR", "uploads"),
            output_dir=os.getenv("OUTPUT_DIR", "outputs"),
            max_file_size=int(os.getenv("MAX_FILE_SIZE", 10 * 1024 * 1024))
        )


@lru_cache()
def get_settings():
    return Settings()
