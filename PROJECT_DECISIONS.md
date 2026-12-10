# Product decisions — The Hindu Reader v1.0

This file records the implementation scope selected in the project conversation. Where it differs from the original PRD, these later decisions take precedence.

## Confirmed v1 scope
- Single personal user; no user accounts, roles, or user management.
- Streamlit user interface with FastAPI backend and SQLAlchemy persistence.
- Local-first development. Cloud PostgreSQL and durable object storage are deployment-stage configuration tasks.
- Newspaper date means the printed issue date. Multiple PDF files may belong to one date.
- Upload the original PDF and render page images from it.
- No OCR, automatic article detection, automatic heading extraction, or AI automation.
- User manually creates any number of article records per page and pastes saved learning content manually.
- No advanced knowledge-management or search features.
- Date dropdown for choosing a newspaper issue date.
- Dashboard: newspaper dates, PDF count, total pages, completed pages, pending pages, completion percentage, and incomplete newspapers with their pending page numbers.

## Completion rule
A page is completed only when all manually created articles on it have at least one saved content record. A page with zero articles is not automatically completed: it must be explicitly marked “No articles on this page”.

## Data ownership
PostgreSQL (or local SQLite during local-first setup) stores metadata and article learning content. Original PDFs and page-render images are stored in a filesystem storage adapter for local development. Production deployment must use durable object storage; do not rely on an ephemeral Streamlit host filesystem.

## Manual ChatGPT boundary
The application stores a ChatGPT Project URL and a configurable prompt. It can open the configured URL and prepare prompt text. The user attaches the page image, submits the prompt, and pastes the response back. The app does not control a private ChatGPT tab or read its conversations.

## Deferred
Clipboard PDF import, direct URL import, OCR, AI APIs, reading-time analytics, multi-user support, advanced search, cloud deployment, object-storage integration, and production access protection.


## PDF rendering implementation update (v1.1)

- PDF pages are rendered in the user's browser using Mozilla PDF.js (3.11.174) at approximately 130 DPI.
- The browser submits the original PDF plus repeated `page_images` JPEG fields to `POST /api/pdfs`.
- FastAPI validates and stores the source PDF and ordered JPEG pages; SQLAlchemy page records use the uploaded image paths.
- PyMuPDF was removed from Python requirements and backend imports because Windows Smart App Control blocked its native `_mupdf.pyd` module on the user's personal Lenovo laptop.
- The Streamlit page uses a browser upload widget and direct API upload; after success, the user clicks **Refresh library**.
- PDF.js is loaded from cdnjs, so the browser needs internet access when rendering. No OCR or automatic article extraction is introduced.
