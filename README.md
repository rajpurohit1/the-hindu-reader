# The Hindu Reader — Personal Newspaper Reading Platform (v1.1)

A clean-slate, single-user newspaper reading workspace. Upload newspaper PDFs, group them by their printed date, open rendered pages, manually add article headings/text, paste saved ChatGPT explanations, and track page completion.

## What this version does

- Upload original PDF files and retain them as source documents.
- Render each PDF page to a JPEG preview in the browser using Mozilla PDF.js, then upload those images with the original PDF.
- Group multiple PDFs under one newspaper date.
- Select a date from the Newspaper Library and open any PDF/page.
- Manually add any number of articles to a page (zero, one, three, five, etc.).
- Save multiple learning-content entries per article without overwriting previous entries.
- Configure a ChatGPT Project URL and editable default study prompt.
- Show dashboard totals, progress percentage, incomplete dates and their pending pages.
- Treat a page as completed only when every manually added article has at least one saved content entry. A page with no articles is pending until explicitly marked **No articles on this page**.
- Keep the database and storage configurable for later PostgreSQL and cloud object-storage deployment.

## Explicitly not included

No OCR, no automatic article extraction, no AI API calls, no automatic ChatGPT conversation reading/submission, no user accounts/roles, no advanced knowledge-management system, and no Excel production database.

## Requirements

- Windows 10/11
- Python 3.11+ (3.12 recommended)
- Internet only for installing Python packages on first setup

## Run locally (Windows)

1. Extract this ZIP to a normal writable folder, e.g. `C:\TheHinduReader`.
2. Double-click `run_backend.bat`. First run creates `.venv`, installs packages, creates `.env` and starts FastAPI at `http://127.0.0.1:8000`. The launcher also checks/installs the current requirements on later starts.
3. Keep that terminal open. Open a second terminal in the same folder and run `run_frontend.bat`.
4. Streamlit opens in your browser. If it does not, open `http://localhost:8501`.
5. API health check: `http://127.0.0.1:8000/api/health`; API docs: `http://127.0.0.1:8000/docs`.

The app creates `the_hindu_reader.db` and stores original PDFs and rendered page images in `storage/` by default. The backend does not import PyMuPDF or load its native `_mupdf.pyd` DLL. Back up both the database file and `storage/` folder.

## Manual workflow

1. Upload a PDF and set its printed newspaper date.
2. Open Newspaper Library → select date → open PDF.
3. Select a page.
4. Add each article heading (and optionally its text) manually.
5. Open the configured ChatGPT Project, attach the page image yourself, and use the configured prompt.
6. Paste each article's response into that article's **Save new ChatGPT response** field.
7. The page becomes completed when every article on that page has at least one saved content record.
8. If a page genuinely contains no articles, use **Mark: No articles on this page**.

## Configuration

Edit `.env`:

```env
DATABASE_URL=sqlite:///./the_hindu_reader.db
STORAGE_ROOT=./storage
MAX_UPLOAD_MB=100
PAGE_RENDER_DPI=130
```

For a PostgreSQL deployment, use a PostgreSQL SQLAlchemy URL such as `postgresql+psycopg://USER:PASSWORD@HOST/DBNAME?sslmode=require`. Keep credentials in the host's secrets/environment settings; do not commit `.env`.

`STORAGE_ROOT` is currently a local filesystem storage adapter. Before public/cloud deployment, replace it with durable object storage (e.g. Cloudflare R2 or S3-compatible storage) and configure a persistent PostgreSQL database. Streamlit-host local disk is not treated as permanent storage. This ZIP is a local-first build, not a production cloud deployment.

## Current limitations / honest behavior

- PDF paste from clipboard and URL import are not implemented in this first build; use Browse/Upload.
- OCR text copy is intentionally absent because OCR is out of scope.
- ChatGPT is manual: browser security does not let this app inject prompts into a private ChatGPT tab or submit messages on your behalf.
- PDF page images are rendered in your browser during upload using PDF.js loaded from cdnjs; an internet connection is required for the PDF.js library on first use. The backend stores the original PDF and the browser-rendered JPEG pages. Very large PDFs may take time; do not close the backend terminal while processing.
- No login is included. Do not expose this local build publicly without adding access protection and production security controls.
- The first version uses SQLAlchemy `create_all` for local schema bootstrap. Before production rollout, introduce and review Alembic migrations and backups.

## Project structure

```text
the_hindu_reader/
  backend/app/       FastAPI routes, SQLAlchemy models, config and DB
  frontend/          Streamlit application
  storage/           Local PDF and page-image storage (created at runtime)
  tests/             Basic API tests
  requirements.txt
  .env.example
  run_backend.bat
  run_frontend.bat
```

## Tests

With the virtual environment active:

```powershell
pytest -q
```

## Data integrity notes

- Newspaper date is the printed issue date, not upload date.
- Multiple PDF records may share the same date.
- SHA-256 detects identical uploaded PDFs; duplicates are rejected rather than overwritten.
- Page completion is derived from its article/content records or the explicit no-article flag. The dashboard counts page records, not date groups, so multiple PDFs on one date do not double-count pages.
