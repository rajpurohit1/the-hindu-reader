from datetime import date, datetime
from pydantic import BaseModel, Field

class ArticleCreate(BaseModel):
    heading: str = Field(min_length=1, max_length=500)
    article_text: str | None = None

class ArticleUpdate(BaseModel):
    heading: str | None = Field(default=None, max_length=500)
    article_text: str | None = None

class ContentCreate(BaseModel):
    content: str = Field(min_length=1)
    content_type: str = "ai_explanation"

class NoArticlesUpdate(BaseModel):
    has_no_articles: bool

class SettingsUpdate(BaseModel):
    chatgpt_project_url: str = ""
    default_prompt: str = "Explain this newspaper article in simple, clear English. Explain the context, difficult terms, important facts and relevance for competitive examinations. Use clear headings and do not omit important information."

class UploadResponse(BaseModel):
    id: str
    newspaper_date: date
    original_filename: str
    page_count: int
    duplicate_warning: bool = False
