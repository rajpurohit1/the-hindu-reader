from pathlib import Path
from datetime import datetime
import hashlib, uuid, re
from fastapi import FastAPI, Depends, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select, func
from .database import Base, engine, get_db
from .config import settings
from . import models, schemas

app = FastAPI(title="The Hindu Reader API", version="1.3.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "OPTIONS"],
    allow_headers=["*"],
)
Base.metadata.create_all(bind=engine)

@app.get("/api/health")
def health(): return {"status": "ok", "service": "The Hindu Reader API"}

@app.post("/api/pdfs", response_model=schemas.UploadResponse)
async def upload_pdf(
    file: UploadFile = File(...),
    page_images: list[UploadFile] = File(...),
    newspaper_date: str = Form(...),
    publication: str = Form("The Hindu"),
    edition: str = Form(""),
    db: Session = Depends(get_db),
):
    """Save the source PDF and page images rendered in the browser with PDF.js.

    Rendering in the browser avoids loading a native PDF DLL on Windows, which
    can be blocked by Smart App Control / Code Integrity policies.
    """
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Please upload a PDF file.")
    try:
        issue_date = datetime.strptime(newspaper_date, "%Y-%m-%d").date()
    except ValueError:
        raise HTTPException(400, "Newspaper date must be YYYY-MM-DD.")

    data = await file.read()
    if len(data) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(413, f"PDF exceeds {settings.max_upload_mb} MB limit.")
    if not data.startswith(b"%PDF"):
        raise HTTPException(400, "The uploaded file is not a valid PDF.")
    if not page_images:
        raise HTTPException(400, "No rendered page images were received. Please retry the upload.")
    if len(page_images) > 500:
        raise HTTPException(400, "A single PDF cannot exceed 500 pages in this version.")

    digest = hashlib.sha256(data).hexdigest()
    duplicate = db.scalar(select(models.NewspaperPDF).where(models.NewspaperPDF.sha256 == digest))
    if duplicate:
        raise HTTPException(409, f"This exact PDF is already in your library (date: {duplicate.newspaper_date}, file: {duplicate.original_filename}).")

    # Read and validate all page images before writing any permanent files.
    rendered_pages = []
    for index, image_file in enumerate(page_images, start=1):
        image_data = await image_file.read()
        if len(image_data) < 4 or not image_data.startswith(b"\xff\xd8\xff"):
            raise HTTPException(400, f"Rendered page {index} is not a valid JPEG image.")
        if len(image_data) > 25 * 1024 * 1024:
            raise HTTPException(413, f"Rendered page {index} is larger than 25 MB.")
        rendered_pages.append(image_data)

    pdf_id = str(uuid.uuid4())
    safe_name = re.sub(r"[^A-Za-z0-9._-]+", "_", Path(file.filename).name)[:180]
    pdf_dir = settings.storage_path / "pdfs"
    img_dir = settings.storage_path / "pages" / pdf_id
    pdf_dir.mkdir(parents=True, exist_ok=True)
    img_dir.mkdir(parents=True, exist_ok=True)
    stored = f"{pdf_id}_{safe_name}"
    pdf_path = pdf_dir / stored
    created_images = []
    try:
        pdf_path.write_bytes(data)
        record = models.NewspaperPDF(
            id=pdf_id,
            newspaper_date=issue_date,
            publication=publication.strip() or "The Hindu",
            edition=edition.strip() or None,
            original_filename=Path(file.filename).name,
            stored_filename=stored,
            file_path=str(pdf_path),
            sha256=digest,
            file_size=len(data),
            page_count=len(rendered_pages),
        )
        for idx, image_data in enumerate(rendered_pages, start=1):
            image_path = img_dir / f"page_{idx:04d}.jpg"
            image_path.write_bytes(image_data)
            created_images.append(image_path)
            record.pages.append(models.NewspaperPage(page_number=idx, image_path=str(image_path)))
        db.add(record)
        db.commit()
    except Exception:
        db.rollback()
        pdf_path.unlink(missing_ok=True)
        for image_path in created_images:
            image_path.unlink(missing_ok=True)
        try:
            img_dir.rmdir()
        except OSError:
            pass
        raise

    return {
        "id": pdf_id,
        "newspaper_date": issue_date,
        "original_filename": record.original_filename,
        "page_count": record.page_count,
    }

@app.get("/api/dates")
def list_dates(db: Session = Depends(get_db)):
    rows = db.execute(select(models.NewspaperPDF.newspaper_date, func.count(models.NewspaperPDF.id), func.sum(models.NewspaperPDF.page_count)).group_by(models.NewspaperPDF.newspaper_date).order_by(models.NewspaperPDF.newspaper_date.desc())).all()
    return [{"date": str(d), "pdf_count": n, "page_count": p or 0} for d,n,p in rows]

@app.get("/api/newspapers")
def newspapers_by_date(newspaper_date: str, db: Session = Depends(get_db)):
    try: chosen = datetime.strptime(newspaper_date, "%Y-%m-%d").date()
    except ValueError: raise HTTPException(400, "Date must be YYYY-MM-DD")
    rows = db.scalars(select(models.NewspaperPDF).where(models.NewspaperPDF.newspaper_date == chosen).order_by(models.NewspaperPDF.created_at.desc())).all()
    return [{"id":x.id,"filename":x.original_filename,"publication":x.publication,"edition":x.edition,"page_count":x.page_count} for x in rows]

@app.get("/api/dashboard")
def dashboard(db: Session = Depends(get_db)):
    pages = db.scalars(select(models.NewspaperPage).options(selectinload(models.NewspaperPage.articles).selectinload(models.Article.contents), selectinload(models.NewspaperPage.pdf))).all()
    total = len(pages); completed = pending = 0; no_article = 0; incomplete = {}; pdf_progress = {}
    for p in pages:
        done = p.has_no_articles or (len(p.articles) > 0 and all(len(a.contents) > 0 for a in p.articles))
        if p.has_no_articles: no_article += 1
        if done: completed += 1
        else: pending += 1

        issue_date = str(p.pdf.newspaper_date)
        progress_item = pdf_progress.setdefault(p.pdf.id, {
            "pdf_id": p.pdf.id,
            "filename": p.pdf.original_filename,
            "date": issue_date,
            "total_pages": 0,
            "completed_pages": 0,
            "pending_pages": 0,
            "pending_page_numbers": [],
        })
        progress_item["total_pages"] += 1
        if done:
            progress_item["completed_pages"] += 1
        else:
            progress_item["pending_pages"] += 1
            progress_item["pending_page_numbers"].append(p.page_number)
            item = incomplete.setdefault(issue_date, {"date": issue_date, "pdfs": {}})
            pdf_item = item["pdfs"].setdefault(p.pdf.id, {"pdf_id": p.pdf.id, "filename": p.pdf.original_filename, "pending_pages": []})
            pdf_item["pending_pages"].append(p.page_number)

    for item in pdf_progress.values():
        item["progress_percent"] = round(item["completed_pages"] / item["total_pages"] * 100, 1) if item["total_pages"] else 0
    percent = round(completed / total * 100, 1) if total else 0
    return {
        "total_newspapers": db.scalar(select(func.count(func.distinct(models.NewspaperPDF.newspaper_date))) ) or 0,
        "total_pdfs": db.scalar(select(func.count(models.NewspaperPDF.id))) or 0,
        "total_pages": total,
        "completed_pages": completed,
        "pending_pages": pending,
        "progress_percent": percent,
        "no_article_pages": no_article,
        "pdf_progress": sorted(pdf_progress.values(), key=lambda x: (x["date"], x["filename"]), reverse=True),
        "incomplete_newspapers": [{"date": v["date"], "pdfs": list(v["pdfs"].values())} for v in incomplete.values()],
    }

@app.get("/api/pdfs/{pdf_id}/file")
def original_pdf_file(pdf_id: str, db: Session = Depends(get_db)):
    pdf = db.get(models.NewspaperPDF, pdf_id)
    if not pdf or not Path(pdf.file_path).exists(): raise HTTPException(404, "Original PDF not found")
    return FileResponse(pdf.file_path, media_type="application/pdf", filename=pdf.original_filename, content_disposition_type="inline")

@app.get("/api/pdfs/{pdf_id}")
def pdf_detail(pdf_id: str, db: Session = Depends(get_db)):
    pdf = db.scalar(select(models.NewspaperPDF).where(models.NewspaperPDF.id == pdf_id).options(selectinload(models.NewspaperPDF.pages).selectinload(models.NewspaperPage.articles).selectinload(models.Article.contents)))
    if not pdf: raise HTTPException(404, "PDF not found")
    return {"id": pdf.id, "date": str(pdf.newspaper_date), "publication": pdf.publication, "edition": pdf.edition, "filename": pdf.original_filename, "page_count": pdf.page_count, "pages": [page_summary(p) for p in pdf.pages]}

def page_summary(p):
    status = "completed" if (p.has_no_articles or (len(p.articles)>0 and all(len(a.contents)>0 for a in p.articles))) else ("in_progress" if p.articles else "not_started")
    return {"id": p.id, "page_number": p.page_number, "status": status, "has_no_articles": p.has_no_articles, "article_count": len(p.articles)}

@app.get("/api/pages/{page_id}")
def page_detail(page_id: str, db: Session = Depends(get_db)):
    p = db.scalar(select(models.NewspaperPage).where(models.NewspaperPage.id == page_id).options(selectinload(models.NewspaperPage.articles).selectinload(models.Article.contents), selectinload(models.NewspaperPage.pdf)))
    if not p: raise HTTPException(404, "Page not found")
    p.last_opened_at = datetime.utcnow(); db.commit()
    return {"id":p.id,"pdf_id":p.pdf_id,"page_number":p.page_number,"date":str(p.pdf.newspaper_date),"filename":p.pdf.original_filename,"image_url":f"/api/pages/{p.id}/image","has_no_articles":p.has_no_articles,"status":page_summary(p)["status"],"articles":[{"id":a.id,"heading":a.heading,"article_text":a.article_text,"contents":[{"id":c.id,"content":c.content,"content_type":c.content_type,"created_at":c.created_at.isoformat()} for c in a.contents]} for a in p.articles]}

@app.get("/api/pages/{page_id}/image")
def page_image(page_id: str, db: Session = Depends(get_db)):
    p = db.get(models.NewspaperPage, page_id)
    if not p or not Path(p.image_path).exists(): raise HTTPException(404, "Page image not found")
    return FileResponse(p.image_path, media_type="image/jpeg")

@app.post("/api/pages/{page_id}/articles")
def create_article(page_id: str, body: schemas.ArticleCreate, db: Session = Depends(get_db)):
    p = db.get(models.NewspaperPage, page_id)
    if not p: raise HTTPException(404, "Page not found")
    p.has_no_articles = False
    a = models.Article(page_id=page_id, heading=body.heading.strip(), article_text=body.article_text)
    db.add(a); db.commit(); db.refresh(a)
    return {"id":a.id,"heading":a.heading,"article_text":a.article_text,"contents":[]}

@app.put("/api/articles/{article_id}")
def update_article(article_id: str, body: schemas.ArticleUpdate, db: Session = Depends(get_db)):
    a = db.get(models.Article, article_id)
    if not a: raise HTTPException(404, "Article not found")
    if body.heading is not None: a.heading = body.heading.strip()
    if body.article_text is not None: a.article_text = body.article_text
    a.updated_at = datetime.utcnow(); db.commit(); return {"id":a.id,"heading":a.heading}

@app.post("/api/articles/{article_id}/contents")
def save_content(article_id: str, body: schemas.ContentCreate, db: Session = Depends(get_db)):
    a = db.get(models.Article, article_id)
    if not a: raise HTTPException(404, "Article not found")
    c = models.ArticleContent(article_id=article_id, content=body.content, content_type=body.content_type)
    db.add(c); db.commit(); db.refresh(c)
    return {"id":c.id,"created_at":c.created_at.isoformat()}

@app.post("/api/pages/{page_id}/no-articles")
def set_no_articles(page_id: str, body: schemas.NoArticlesUpdate, db: Session = Depends(get_db)):
    p = db.get(models.NewspaperPage, page_id)
    if not p: raise HTTPException(404, "Page not found")
    if body.has_no_articles and p.articles: raise HTTPException(400, "Delete the manually added articles first, or keep this page as an article page.")
    p.has_no_articles = body.has_no_articles; db.commit(); return {"has_no_articles":p.has_no_articles,"status":page_summary(p)["status"]}

@app.get("/api/settings")
def get_settings(db: Session = Depends(get_db)):
    vals = {x.key:x.value for x in db.scalars(select(models.AppSetting)).all()}
    return {"chatgpt_project_url":vals.get("chatgpt_project_url", ""),"default_prompt":vals.get("default_prompt", "Explain this newspaper article in simple, clear English. Explain the context, difficult terms, important facts and relevance for competitive examinations. Use clear headings and do not omit important information.")}

@app.put("/api/settings")
def update_settings(body: schemas.SettingsUpdate, db: Session = Depends(get_db)):
    for key, value in body.model_dump().items():
        row = db.get(models.AppSetting, key)
        if row: row.value = value
        else: db.add(models.AppSetting(key=key, value=value))
    db.commit(); return {"saved":True}
