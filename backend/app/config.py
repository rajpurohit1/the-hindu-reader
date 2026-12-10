
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path


class Settings(BaseSettings):
    database_url: str = "sqlite:///./the_hindu_reader.db"

    storage_root: str = "./storage"
    max_upload_mb: int = 100
    page_render_dpi: int = 130

    # Supabase Storage
    supabase_url: str = ""
    supabase_secret_key: str = ""
    supabase_bucket: str = "the-hindu-reader-files"
    supabase_service_role_key: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

    @property
    def storage_path(self) -> Path:
        p = Path(self.storage_root).resolve()
        p.mkdir(parents=True, exist_ok=True)
        return p


settings = Settings()
