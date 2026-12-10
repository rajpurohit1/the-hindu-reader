import uuid
from datetime import datetime, date
from sqlalchemy import String, Integer, Date, DateTime, ForeignKey, Text, Boolean, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .database import Base

def uid(): return str(uuid.uuid4())

class NewspaperPDF(Base):
    __tablename__ = "newspaper_pdfs"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    newspaper_date: Mapped[date] = mapped_column(Date, index=True)
    publication: Mapped[str] = mapped_column(String(120), default="The Hindu")
    edition: Mapped[str | None] = mapped_column(String(160), nullable=True)
    original_filename: Mapped[str] = mapped_column(String(255))
    stored_filename: Mapped[str] = mapped_column(String(255), unique=True)
    file_path: Mapped[str] = mapped_column(Text)
    sha256: Mapped[str] = mapped_column(String(64), index=True)
    file_size: Mapped[int] = mapped_column(Integer)
    page_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    pages: Mapped[list["NewspaperPage"]] = relationship(back_populates="pdf", cascade="all, delete-orphan", order_by="NewspaperPage.page_number")

class NewspaperPage(Base):
    __tablename__ = "newspaper_pages"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    pdf_id: Mapped[str] = mapped_column(ForeignKey("newspaper_pdfs.id", ondelete="CASCADE"), index=True)
    page_number: Mapped[int] = mapped_column(Integer)
    image_path: Mapped[str] = mapped_column(Text)
    has_no_articles: Mapped[bool] = mapped_column(Boolean, default=False)
    last_opened_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    pdf: Mapped[NewspaperPDF] = relationship(back_populates="pages")
    articles: Mapped[list["Article"]] = relationship(back_populates="page", cascade="all, delete-orphan", order_by="Article.created_at")
    __table_args__ = (UniqueConstraint("pdf_id", "page_number", name="uq_pdf_page_number"),)

class Article(Base):
    __tablename__ = "articles"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    page_id: Mapped[str] = mapped_column(ForeignKey("newspaper_pages.id", ondelete="CASCADE"), index=True)
    heading: Mapped[str] = mapped_column(String(500))
    article_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    page: Mapped[NewspaperPage] = relationship(back_populates="articles")
    contents: Mapped[list["ArticleContent"]] = relationship(back_populates="article", cascade="all, delete-orphan", order_by="ArticleContent.created_at.desc()")

class ArticleContent(Base):
    __tablename__ = "article_contents"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    article_id: Mapped[str] = mapped_column(ForeignKey("articles.id", ondelete="CASCADE"), index=True)
    content: Mapped[str] = mapped_column(Text)
    content_type: Mapped[str] = mapped_column(String(40), default="ai_explanation")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    article: Mapped[Article] = relationship(back_populates="contents")

class AppSetting(Base):
    __tablename__ = "app_settings"
    key: Mapped[str] = mapped_column(String(100), primary_key=True)
    value: Mapped[str] = mapped_column(Text, default="")
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
