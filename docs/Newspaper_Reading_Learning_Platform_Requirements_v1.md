# Newspaper Reading & Learning Management Platform

## Detailed Product Requirements & Software Architecture --- Version 1.0

**Document type:** Product Requirements Document (PRD) + Functional
Specification + Technical Architecture\
**Status:** Proposed baseline for implementation\
**Version:** 1.0\
**Date:** 10 December 2026\
**Project:** The Hindu Newspaper Reader

------------------------------------------------------------------------

## 1. Product Vision

The product is a personal newspaper reading and learning platform. It is
not merely a PDF viewer. It must let the user collect newspaper PDFs
from different sources, organize them by newspaper date, read every PDF
page individually, work with a configured ChatGPT Project, save the
resulting explanations and personal notes against the exact page, and
return later to continue reading or revise previous learning.

The platform must preserve the relationship:

**Newspaper Date → PDF → Page → Reading Activity → AI Session → Saved
Learning Content**

The original PDF remains the source of truth for the newspaper page. OCR
text, page images, AI explanations, personal notes, reading progress,
and external ChatGPT conversation links are related records, not
replacements for the source PDF.

### 1.1 Primary goals

1.  Make PDF intake extremely smooth, regardless of where the PDF is
    stored.
2.  Support multiple PDFs for the same newspaper date.
3.  Display all pages of a PDF and let the user open them one by one.
4.  Provide separate actions to copy the page image and copy its OCR
    text.
5.  Open the user's configured ChatGPT Project from the reader.
6.  Let the user customize the prompt used for newspaper study.
7.  Prepare the prompt and selected page image for convenient pasting
    into ChatGPT.
8.  Save ChatGPT responses and personal notes against the exact page.
9.  Preserve a link to the relevant ChatGPT conversation where
    available.
10. Support multiple AI study sessions for the same page.
11. Track page-level reading status and resume the last reading
    position.
12. Provide daily, weekly, and monthly reading dashboards.

### 1.2 Non-goals for Version 1.0

-   Building a complete ChatGPT clone inside the platform.
-   Automatically reading a user's private ChatGPT conversations.
-   Automatically extracting ChatGPT responses from the ChatGPT website.
-   Replacing the existing newspaper ingestion, article extraction, or
    article enrichment pipeline.
-   Replacing the original PDF with OCR text or generated page images.
-   Introducing microservices where a modular monolith is sufficient.
-   Introducing an Excel-based production data store.

------------------------------------------------------------------------

## 2. Product Principles

### 2.1 Source preservation

Every page must be traceable to its original PDF. Store the original PDF
and preserve its identity. Page images and OCR text are derived assets.

### 2.2 Page-level learning

Reading progress, saved explanations, personal notes, and AI sessions
must be associated with an individual page, not only with the PDF or
date.

### 2.3 Multiple records, not overwritten history

A page may have several AI sessions and several saved content records.
New learning must not silently overwrite previous learning.

### 2.4 Low-friction user experience

The user should be able to upload, open a page, copy its content, open
ChatGPT, save the response, and move to the next page with minimal
navigation.

### 2.5 Reliable fallback behaviour

Clipboard and browser capabilities differ. The platform must provide
dependable fallback actions whenever a combined action is not supported.

### 2.6 Modular monolith

Keep the existing Python + FastAPI + PostgreSQL + SQLAlchemy + Alembic
architecture. Add separate modules within the existing backend rather
than introducing independent services prematurely.

------------------------------------------------------------------------

## 3. Main User Workflow

1.  User opens Newspaper Library.
2.  User selects a newspaper date or enters a new date.
3.  User adds one or more PDF files using Browse, Drag & Drop, Clipboard
    Paste, or a direct PDF URL.
4.  Platform validates and stores the original PDF.
5.  Platform reads PDF metadata and determines the page count.
6.  Platform creates page records and generates page previews/images as
    required.
7.  OCR text is associated with each page when available.
8.  User opens a PDF and sees its page list/thumbnails.
9.  User selects any page and opens the Page Reading Workspace.
10. User copies the page image, OCR text, or both.
11. User opens the configured ChatGPT Project.
12. Platform prepares the configured prompt and selected page content
    for pasting.
13. User studies the page in ChatGPT.
14. User returns to the platform and pastes the ChatGPT response into
    the page's learning area.
15. User optionally adds personal notes and saves the ChatGPT
    conversation URL.
16. Platform records the AI session and saved content.
17. User marks the page as completed, or the platform offers to mark it
    completed after saving.
18. Dashboard metrics and pending-page lists update.
19. Later, user opens the same page and can read saved content or reopen
    the linked ChatGPT conversation.

------------------------------------------------------------------------

## 4. Functional Modules

### 4.1 Module A --- Newspaper Upload & Intake

The upload experience is a critical part of the product and must support
several ways to provide a PDF.

#### A1. Supported intake methods

**1. Browse Files** - Open the operating system's file picker. - Allow
the user to select a PDF from any accessible local folder, drive, or
mounted location. - Support multiple file selection where the browser
permits it.

**2. Drag & Drop** - Provide a visible drop zone. - Accept PDF files
dragged from the desktop or file manager. - Show file names and upload
progress. - Reject unsupported file types with a clear message.

**3. Clipboard Paste** - Provide a paste area and support Ctrl+V / Cmd+V
when the browser exposes a file or image item from the clipboard. - If a
copied PDF file is not exposed by the browser/operating system
clipboard, explain that limitation and offer Browse Files as the
immediate fallback. - Do not promise that copying a PDF in every file
manager will always make the PDF available to a browser paste event.
This behaviour is browser- and operating-system-dependent.

**4. Import from URL** - Accept a direct URL to a publicly accessible
PDF. - Validate that the response is actually a PDF and handle redirects
and access errors. - Do not treat a normal web page URL as a PDF URL
unless a supported download process is explicitly implemented. - Do not
attempt to bypass authentication, paywalls, or access restrictions. -
Show clear errors for inaccessible or expired URLs.

#### A2. Upload metadata

Capture: - Newspaper date (required). - Newspaper/publication name
(required or selectable from configured list). - Optional
edition/section name (e.g. National, Editorial, Supplement). - Original
file name. - File size. - MIME/content type. - File checksum/hash. -
Upload timestamp. - Processing status.

The newspaper date is the date printed on the newspaper, not necessarily
the date/time the file is uploaded. The user must be able to select an
older date.

#### A3. Multiple PDFs on the same date

-   One newspaper date may contain any number of PDF records.
-   Date must not be unique in the PDF table.
-   Each PDF must have its own identity, title/edition, page count, file
    path, and processing status.
-   The library groups PDFs by newspaper date.
-   The user can add more PDFs to a date that already exists.

#### A4. Upload interaction and feedback

For each file, display: - File name. - File size. - Upload progress. -
Validation result. - Processing state. - Page count once available. -
Error details and retry action if processing fails.

Suggested states: - `selected` - `uploading` - `uploaded` -
`validating` - `processing` - `processed` - `failed`

Do not block the entire library while a large PDF is processing. Upload
and processing should be asynchronous where appropriate.

#### A5. Duplicate detection

-   Calculate a checksum such as SHA-256 for the original file.
-   Detect an identical file already stored.
-   Show a duplicate warning and let the user cancel or intentionally
    add another record if there is a valid reason.
-   Do not rely only on file name for duplicate detection.
-   Do not silently overwrite an existing PDF.

#### A6. PDF validation and resilience

Validate: - File extension and actual content type. - File size against
configurable limits. - PDF readability and page count. -
Encrypted/password-protected PDF status. - Corrupt or unsupported files.

Show actionable errors. Preserve already-uploaded files if a later
page-image or OCR step fails.

------------------------------------------------------------------------

### 4.2 Module B --- Newspaper Library

The library is the date-wise entry point to the user's newspaper
collection.

#### B1. Date grouping

-   Group all PDF records by newspaper date.
-   Show the number of PDFs and total pages for each date.
-   Show aggregate read, pending, and in-progress page counts.
-   Allow the user to open a date and see all PDFs belonging to it.

#### B2. Filters and search

Provide filters for: - Date range. - Newspaper name. -
Edition/section. - Processing status. - Reading status: Not Started, In
Progress, Completed, Skipped.

#### B3. Date detail view

For a selected date, display: - All PDFs. - PDF name/edition. - Page
count. - Processing status. - Reading progress. - Last opened page,
where available. - Open Reader action.

#### B4. Empty and incomplete states

-   If a date has no PDFs, show an Add PDF action.
-   If processing is incomplete, show the current status.
-   If a PDF has failed processing, allow retry without requiring
    re-upload where possible.

------------------------------------------------------------------------

### 4.3 Module C --- PDF Page Reader

The reader is the primary working screen.

#### C1. Reader layout

Use a responsive three-area layout on desktop:

1.  **Left panel:** page thumbnails and page navigation.
2.  **Centre panel:** selected PDF page image/viewer.
3.  **Right panel:** page actions, saved learning content, notes, and
    ChatGPT session history.

On smaller screens, convert side panels into collapsible drawers or
tabs. The page itself must remain readable.

#### C2. Page navigation

Support: - Thumbnail list of all pages. - Previous/Next page. - Direct
page-number navigation. - Current page number and total page count. -
Keyboard navigation where appropriate. - Resume from last opened page. -
Clear indicator for the current page.

A PDF with 10, 15, or hundreds of pages must use the same navigation
model. Load thumbnails and page assets efficiently rather than
downloading every full-size image at once.

#### C3. Page viewer

Support: - Zoom in/out. - Fit to width and fit to page. - Full-screen
viewing. - Responsive rendering. - Page rotation if technically
supported by the viewer. - Loading and error states.

The original PDF remains authoritative. A rendered page image is a
derived display asset.

#### C4. Copy actions

Provide separate actions:

**Copy Image** - Copy the selected page image to the clipboard when
supported. - Provide a download-image fallback if clipboard image
writing is unavailable. - Do not imply that a screenshot or preview is
the original PDF page file. The image should be rendered from the
original page at an appropriate resolution.

**Copy Text** - Copy the selected page's OCR text. - If OCR is not
available, show an unavailable state and offer OCR processing/retry if
supported. - Optionally include page metadata (newspaper name, date, PDF
title, page number) in a separate copy action.

**Copy Complete Input** - Prepare the configured prompt plus page
content for ChatGPT. - Prefer a combined clipboard operation containing
prompt text and page image if the browser supports it. - Test the actual
clipboard format and ChatGPT paste behaviour in supported browsers. - If
combined text+image clipboard writing is not supported, provide clear
fallback buttons: Copy Prompt + Text and Copy Page Image. - Never claim
that image and text were copied together unless the browser confirms the
clipboard write succeeded.

#### C5. Page status indicators

Show page status in the thumbnail list: - Not Started. - In Progress. -
Completed. - Skipped.

The current page must have a separate current-selection indicator. A
selected page is not automatically a completed page.

------------------------------------------------------------------------

### 4.4 Module D --- ChatGPT Project Integration

Version 1.0 uses user-directed/manual ChatGPT interaction. The platform
prepares content and opens the configured destination; the user remains
in control of pasting and submitting the prompt.

#### D1. Configuration settings

Provide a ChatGPT Settings screen with: - Configuration name. - ChatGPT
Project URL. - Default prompt. - Optional alternative
prompts/templates. - Active/inactive state. - Created/updated
timestamps.

The user must be able to edit the URL and prompt without code changes.

#### D2. Prompt management

-   Provide a prompt editor.
-   Support a default prompt and optional named prompt templates.
-   Save prompt versions or snapshots for historical traceability.
-   Let the user choose which prompt to use for a page/session.
-   Store the exact prompt snapshot with each AI reading session.

Example default prompt:

> Explain the following newspaper page in simple, clear English. Explain
> the important news and concepts, provide necessary background, clarify
> difficult terms, identify important facts, and explain its relevance
> for competitive examinations. Organize the explanation with useful
> headings. Do not omit important information from the page.

This is only an editable example. The user owns the final prompt.

#### D3. Open ChatGPT action

When the user clicks ChatGPT: 1. Open the configured Project URL in a
new tab/window. 2. Prepare the selected prompt and page content in the
platform. 3. Offer Copy Prompt, Copy Image, Copy OCR Text, and Copy
Complete Input actions. 4. Show clear feedback for successful or failed
clipboard operations.

Browser popup blockers may prevent a delayed tab opening. Open the
destination directly from the user's click event and avoid waiting for
asynchronous processing before opening it.

#### D4. Important integration limitations

-   A normal website cannot silently control the ChatGPT page or inject
    text into its input field.
-   A project URL opening does not itself create a new ChatGPT
    conversation with the desired content.
-   Clipboard copy can prepare content, but the user must paste it into
    ChatGPT.
-   Combined text-and-image clipboard support varies by browser and
    operating system.
-   If a combined clipboard action fails, the UI must provide separate
    copy actions.
-   The platform must not claim that a prompt was submitted to ChatGPT
    unless a supported integration confirms it.

#### D5. Future API integration

Keep the architecture ready for a future OpenAI API integration, but do
not make it a Version 1.0 dependency. API conversations and ChatGPT
Project conversations are distinct mechanisms. API integration should be
implemented as a separate provider/service module with its own
credentials, usage controls, and data handling.

------------------------------------------------------------------------

### 4.5 Module E --- AI Reading Sessions & Conversation History

A page may be studied multiple times. Therefore, the relationship must
be Page → Many AI Sessions.

#### E1. AI session fields

Each session should record: - Page ID. - ChatGPT configuration ID, if
used. - Session date/time. - Prompt snapshot. - Prompt template/version,
if applicable. - Conversation URL, entered or saved by the user. -
Session purpose or title (optional). - Session status. - Created/updated
timestamps.

#### E2. Conversation URL

After working in ChatGPT, the user can paste the relevant conversation
URL into the session record.

The platform must: - Validate that it is a plausible URL. - Store it as
an external reference. - Display an Open Original Conversation action. -
Make clear that access depends on the user's ChatGPT account and the
conversation remaining available. - Never assume it can retrieve private
conversation contents from the URL.

The Project URL and Conversation URL are different fields: - **Project
URL:** the configured ChatGPT Project destination. - **Conversation
URL:** the particular discussion associated with one page-reading
session.

#### E3. Multiple sessions

Example: - Session 1: Initial explanation. - Session 2: Follow-up
questions and clarification. - Session 3: Revision.

Do not overwrite Session 1 when Session 2 is created.

------------------------------------------------------------------------

### 4.6 Module F --- Saved Learning Content & Personal Notes

#### F1. Saved content

The user must be able to paste the response received from ChatGPT into
the platform and save it against the current page and AI session.

Capture: - Page ID. - AI session ID, when applicable. - Content type. -
Response content. - Saved timestamp. - Optional title. - Optional
source/conversation URL.

#### F2. Personal notes

Allow separate personal notes that are not confused with AI-generated
content.

Suggested content types: - `ai_explanation` - `personal_note` -
`important_points` - `revision_note` - `question`

#### F3. Multiple records and history

-   A page can have multiple saved content records.
-   New content must not overwrite previous records by default.
-   Allow editing where appropriate, with updated timestamps or version
    history.
-   Allow the user to read saved content without opening ChatGPT.
-   Show content chronologically, newest or oldest first as a
    user-selectable preference.

#### F4. Save workflow

1.  User opens the selected page.
2.  User opens the Saved Learning area.
3.  User pastes ChatGPT response.
4.  User optionally adds personal notes.
5.  User optionally pastes the ChatGPT conversation URL.
6.  User selects Save.
7.  Backend saves the content and its relationships.
8.  Page status can be updated to Completed through an explicit action
    or a clearly presented save-and-complete action.

Saving notes and marking a page complete should be related but
independently controllable. A user may complete a page without writing
notes, or save notes before finishing the page.

------------------------------------------------------------------------

### 4.7 Module G --- Reading Progress Tracker

Reading status is tracked at page level.

#### G1. Status values

-   `not_started`
-   `in_progress`
-   `completed`
-   `skipped`

#### G2. Status rules

-   Opening a page may move it to In Progress, subject to the chosen
    product rule.
-   Selecting a thumbnail alone should not automatically mark a page
    Completed.
-   User can explicitly mark a page Completed.
-   User can reopen a completed page and update its status if required.
-   Skipped pages remain visible and must not be counted as completed.
-   Progress calculations must use clearly defined denominators.

#### G3. Resume reading

Store the last opened page for each PDF (and, if multi-user is
introduced, per user).

Provide: - Last opened PDF. - Last opened page. - Last reading
timestamp. - Resume Reading action. - First Pending Page action.

#### G4. Reading sessions and time

Record reading sessions with: - Page ID. - Start time. - End time. -
Active seconds. - Optional idle seconds.

Do not treat the entire time a browser tab is open as active reading
time. Use activity/idle rules and allow session recovery if the browser
closes unexpectedly.

------------------------------------------------------------------------

### 4.8 Module H --- Reading Dashboard & Analytics

The dashboard provides an overview of the user's reading activity.

#### H1. Key metrics

-   Total PDFs.
-   Total pages.
-   Completed pages.
-   Pending pages.
-   In-progress pages.
-   Skipped pages.
-   Overall completion percentage.
-   Total active reading time.
-   Average reading time per page.

#### H2. Daily view

For each date, show: - Number of PDFs. - Total pages. - Completed
pages. - Pending pages. - Reading percentage. - Total reading time. -
Pending PDF/page shortcuts.

#### H3. Weekly and monthly analytics

Show: - Pages completed per day. - Reading time per day. - Weekly and
monthly totals. - Completion trends. - Reading consistency.

#### H4. Pending reading list

List dates and PDFs that have unfinished pages. Provide: - Open first
pending page. - Resume last opened page. - View all pages. - Filter by
oldest pending or date.

#### H5. Calculation rules

-   Total pages = count of pages belonging to included/processed PDFs.
-   Completed pages = count of pages whose current status is Completed.
-   Pending pages should be clearly defined. Recommended default: Not
    Started + In Progress. Show Skipped separately.
-   Completion percentage = Completed / (Total - Skipped) × 100, if
    skipped pages are excluded from the completion denominator.
-   Dashboard calculations must not double-count pages when multiple
    PDFs exist for one date.

------------------------------------------------------------------------

## 5. Information Architecture / Navigation

Recommended primary navigation:

1.  Dashboard
2.  Newspaper Library
3.  Upload Newspaper
4.  Reading History
5.  ChatGPT Settings

Within a PDF: - PDF Overview - Page Reader - Processing Status

Within a page: - Page Viewer - Copy Actions - ChatGPT Actions - Saved
Learning - AI Session History - Personal Notes - Reading Status

Keep the main reader uncluttered. Show four primary actions: 1. Copy
Page 2. ChatGPT 3. My Content 4. Mark Read

Place less frequently used actions (download, rotate, metadata, delete,
retry OCR, etc.) in a More Options menu.

------------------------------------------------------------------------

## 6. Proposed Data Model

The following is a logical model for the new functionality. It is not
permission to recreate or replace existing tables without inspecting the
current production schema. Reuse existing PDF, page, and article
entities wherever possible.

### 6.1 Existing entities to inspect and reuse

-   `pdfs` (or the existing equivalent).
-   `pages` (or the existing equivalent).
-   `articles` and article-to-page relationships, if already
    implemented.

The existing PDF and Page primary keys should be retained. Do not
introduce a second competing PDF/Page source of truth.

### 6.2 New or extended entities

#### A. `page_reading_progress`

Purpose: one current progress record per page per reader.

Suggested fields: - `id` UUID primary key. - `page_id` UUID foreign
key. - `user_id` nullable initially if the platform is strictly
single-user; required for multi-user mode. - `status` enum/string. -
`started_at` nullable timestamp. - `completed_at` nullable timestamp. -
`last_opened_at` nullable timestamp. - `created_at`, `updated_at`.

Constraints: - Unique `(page_id, user_id)` for multi-user mode. - For
single-user mode, enforce one progress record per page. - Use
appropriate indexes for status and user/date queries.

#### B. `chatgpt_configs`

Purpose: configurable external ChatGPT destinations and prompts.

Suggested fields: - `id` UUID primary key. - `name`. - `project_url`. -
`default_prompt`. - `is_active`. - `created_at`, `updated_at`.

Do not store API secrets in this table. API credentials, if introduced
later, belong in secure secret management.

#### C. `ai_reading_sessions`

Purpose: record each separate ChatGPT study session for a page.

Suggested fields: - `id` UUID primary key. - `page_id` UUID foreign
key. - `user_id` nullable initially. - `chatgpt_config_id` nullable
foreign key. - `session_title` nullable. - `prompt_snapshot` text. -
`conversation_url` nullable. - `session_status`. - `started_at`,
`ended_at` nullable timestamps. - `created_at`, `updated_at`.

A page can have many sessions. Do not put a single conversation URL
directly on the Page record.

#### D. `page_learning_contents`

Purpose: store AI responses and other learning content.

Suggested fields: - `id` UUID primary key. - `page_id` UUID foreign
key. - `ai_session_id` nullable foreign key. - `content_type`. - `title`
nullable. - `content` text or structured content format. - `created_at`,
`updated_at`.

A page can have many content records. An AI session can also produce
multiple content records.

#### E. `page_notes`

This may be a separate table or a content type in
`page_learning_contents`. Choose one consistent model. Avoid storing the
same note in both tables.

If separate: - `id` UUID primary key. - `page_id` UUID foreign key. -
`user_id` nullable initially. - `note_content`. - `created_at`,
`updated_at`.

#### F. `reading_sessions`

Purpose: measure reading time.

Suggested fields: - `id` UUID primary key. - `page_id` UUID foreign
key. - `user_id` nullable initially. - `started_at`. - `ended_at`. -
`active_seconds`. - `idle_seconds` optional. - `created_at`.

#### G. PDF and Page extensions

Inspect existing schema before adding fields. Potential fields, if not
already present: - PDF: `newspaper_date`, `publication_name`,
`edition_name`, `file_name`, `file_hash`, `storage_path`, `file_size`,
`total_pages`, `processing_status`, `uploaded_at`. - Page: `pdf_id`,
`page_number`, `image_path`, `ocr_text`, `ocr_status`, `created_at`.

### 6.3 Relationships

-   One PDF has many Pages.
-   One Page has zero or one current Reading Progress record per user.
-   One Page has many AI Reading Sessions.
-   One AI Reading Session has many Saved Learning Content records.
-   One Page has many Personal Notes.
-   One Page has many Reading Sessions.
-   One ChatGPT Configuration can be referenced by many AI Reading
    Sessions.
-   One Page may have many extracted Articles if supported by the
    existing article model.

### 6.4 Data integrity

-   Use UUIDs for production entities, consistent with the existing
    platform.
-   Use foreign keys and appropriate delete policies.
-   Do not cascade-delete saved learning history accidentally when a
    user removes a PDF. Prefer an explicit archive/delete workflow and
    preserve auditability.
-   Store timestamps in UTC; display them in the user's local timezone.
-   Use database constraints for unique progress records.
-   Add indexes for date grouping, PDF-to-page lookup, page status, and
    session history.
-   Keep original PDF storage separate from relational metadata.

------------------------------------------------------------------------

## 7. Storage and PDF Processing Architecture

### 7.1 Storage responsibilities

**Object storage / file storage:** - Original PDF. - Generated page
preview images. - Optional high-resolution page images.

**PostgreSQL:** - PDF metadata. - Page metadata. - OCR text (or a
reference to separately stored text if large). - Reading progress. - AI
sessions. - Conversation URLs. - Saved content and notes. - Reading
session metrics.

Do not store large PDF binary files directly in ordinary relational
columns unless there is a specific, justified requirement.

### 7.2 Processing pipeline

1.  Receive PDF.
2.  Validate file.
3.  Calculate checksum.
4.  Save original PDF to durable storage.
5.  Create/update PDF metadata.
6.  Read page count.
7.  Create Page records.
8.  Generate thumbnails/page images as needed.
9.  Run OCR where required.
10. Save OCR text and OCR status per page.
11. Mark PDF processing status.
12. Make the PDF available in the Library/Reader.

Processing should be restartable and idempotent. If OCR fails, the
uploaded PDF and generated page records should not be lost.

### 7.3 Processing states

PDF-level: - `uploaded` - `validating` - `processing` -
`partially_processed` - `processed` - `failed`

Page-level OCR: - `pending` - `processing` - `completed` - `failed` -
`not_required`

The UI must distinguish PDF upload success from OCR completion.

------------------------------------------------------------------------

## 8. API Design

Use the existing `/api/v1` convention. Exact route names should be
reconciled with existing routers before implementation.

  ---------------------------------------------------------------------------------------------
  Endpoint                                      Method                  Purpose
  --------------------------------------------- ----------------------- -----------------------
  `/api/v1/pdfs`                                POST                    Upload a PDF

  `/api/v1/pdfs/import-url`                     POST                    Import a direct PDF URL

  `/api/v1/pdfs`                                GET                     List/filter PDFs

  `/api/v1/pdfs/{pdf_id}`                       GET                     Get PDF details

  `/api/v1/pdfs/{pdf_id}`                       DELETE                  Archive/delete through
                                                                        controlled workflow

  `/api/v1/pdfs/{pdf_id}/pages`                 GET                     List pages

  `/api/v1/pages/{page_id}`                     GET                     Get page details

  `/api/v1/pages/{page_id}/content`             GET                     Get OCR text

  `/api/v1/pages/{page_id}/progress`            GET/PUT                 Read/update page
                                                                        progress

  `/api/v1/pages/{page_id}/notes`               GET/POST                List/create notes

  `/api/v1/ai-sessions`                         POST                    Create an AI reading
                                                                        session

  `/api/v1/ai-sessions/{session_id}`            GET/PATCH               Get/update session and
                                                                        conversation URL

  `/api/v1/pages/{page_id}/ai-sessions`         GET                     List page AI sessions

  `/api/v1/ai-sessions/{session_id}/contents`   GET/POST                List/save learning
                                                                        content

  `/api/v1/chatgpt-configs`                     GET/POST                List/create ChatGPT
                                                                        configurations

  `/api/v1/chatgpt-configs/{config_id}`         GET/PUT                 Read/update
                                                                        configuration

  `/api/v1/reading-sessions`                    POST                    Start reading session

  `/api/v1/reading-sessions/{session_id}`       PATCH                   End/update reading
                                                                        session

  `/api/v1/dashboard/summary`                   GET                     Summary metrics

  `/api/v1/dashboard/daily`                     GET                     Daily progress

  `/api/v1/dashboard/trends`                    GET                     Weekly/monthly
                                                                        analytics
  ---------------------------------------------------------------------------------------------

API requirements: - Use Pydantic request/response schemas. - Validate
UUIDs, URLs, statuses, file size, and content types. - Return consistent
error responses. - Use pagination for lists. - Avoid returning large
page images as JSON; serve through protected/static storage URLs as
appropriate. - Enforce authorization if multi-user access is enabled.

------------------------------------------------------------------------

## 9. Frontend UX Requirements

### 9.1 General

-   Responsive desktop-first reading experience, usable on mobile.
-   Clear loading, success, empty, and error states.
-   Keyboard-friendly controls.
-   Accessible labels and focus states.
-   Do not use colour alone to communicate page status.
-   Avoid unnecessary modals and excessive buttons.

### 9.2 Upload

-   Large, obvious upload zone.
-   Browse, drag/drop, paste, and URL import.
-   Multiple file queue.
-   Per-file progress and status.
-   Date and publication metadata.
-   Add more PDFs to an existing date.

### 9.3 Reader

-   Fast page switching.
-   Lazy-load thumbnails and page images.
-   Remember last page.
-   Keep primary actions visible.
-   Allow saved content to be read without opening ChatGPT.
-   Clearly distinguish original page image, OCR text, AI explanation,
    and personal notes.

### 9.4 Dashboard

-   Summary cards.
-   Date-wise progress.
-   Pending reading list.
-   Weekly/monthly charts.
-   Resume Reading shortcuts.

------------------------------------------------------------------------

## 10. Security, Privacy & Reliability

1.  Validate file uploads server-side; never trust only the
    browser-provided extension.
2.  Apply configurable file-size and page-count limits.
3.  Treat imported PDF URLs as untrusted input. Protect against SSRF by
    restricting unsafe schemes, private/internal IP ranges, redirects,
    and unexpected hosts.
4.  Store files with generated storage keys rather than trusting
    user-provided paths.
5.  Do not expose filesystem paths or storage credentials to the
    browser.
6.  Use secure access controls for private PDFs and notes.
7.  Do not store ChatGPT account passwords or session cookies.
8.  Do not attempt to automate private ChatGPT web-page interaction
    through unsupported browser manipulation.
9.  Sanitize rendered user/AI content to prevent script injection.
10. Back up PostgreSQL and original PDF storage.
11. Log processing errors without leaking secrets or sensitive content.
12. Provide a controlled archive/delete process and clarify the effect
    on linked pages and notes.

------------------------------------------------------------------------

## 11. Performance Requirements

-   Upload large files with visible progress; consider resumable/chunked
    uploads if file size and hosting environment require them.
-   Do not generate and send all full-resolution page images at once.
-   Lazy-load page thumbnails.
-   Load the selected page at higher resolution.
-   Paginate long PDF and history lists.
-   Use database indexes for common date, PDF, page, status, and session
    queries.
-   Process OCR and image generation outside the request/response path
    when processing time is significant.
-   Make processing jobs retryable.
-   Avoid recalculating all dashboard metrics on every page request; use
    efficient aggregate queries or cached summaries where justified.

------------------------------------------------------------------------

## 12. Suggested Frontend Screens

1.  **Dashboard**
    -   Total PDFs/pages.
    -   Completed/pending pages.
    -   Reading time.
    -   Daily/weekly/monthly trends.
    -   Pending dates.
    -   Resume Reading.
2.  **Newspaper Library**
    -   Date groups.
    -   PDF cards/list.
    -   Filters and search.
    -   Date-level progress.
3.  **Upload Newspaper**
    -   Browse.
    -   Drag & Drop.
    -   Paste.
    -   Import URL.
    -   Metadata and upload queue.
4.  **PDF Overview**
    -   PDF details.
    -   Total pages.
    -   Processing status.
    -   Reading progress.
    -   Open Reader.
5.  **Page Reader**
    -   Thumbnail sidebar.
    -   Main page viewer.
    -   Copy Image / Copy Text.
    -   ChatGPT action.
    -   My Content.
    -   Mark Read.
6.  **Page Learning History**
    -   Saved explanations.
    -   Personal notes.
    -   AI session list.
    -   Conversation links.
    -   Dates and prompt snapshots.
7.  **ChatGPT Settings**
    -   Project URL.
    -   Prompt editor.
    -   Prompt templates.
    -   Active configuration.
8.  **Reading History**
    -   Calendar/date view.
    -   Completed and pending pages.
    -   Reading sessions.

------------------------------------------------------------------------

## 13. Implementation Phases

### Phase 0 --- Existing System Audit

Before coding: - Inspect current repository structure. - Inspect current
PDF and Page SQLAlchemy models. - Inspect current Alembic head and
migrations. - Inspect existing ingestion and OCR modules. - Inspect
current article-to-page relationships. - Identify reusable storage and
PDF rendering services. - Confirm the dedicated test database and test
commands. - Document the exact schema changes required.

Do not modify the existing UAT pipeline. Do not replace existing
production UUIDs with legacy identifiers. Do not introduce an Excel
bridge into production.

### Phase 1 --- Upload & Newspaper Library

Deliver: - Browse/drag-drop upload. - Clipboard paste where supported. -
Direct PDF URL import. - Multiple PDFs per date. - PDF validation and
duplicate detection. - Storage and processing status. - PDF Library and
date grouping.

### Phase 2 --- PDF Page Reader

Deliver: - Page records and thumbnails. - Individual page viewer. - Page
navigation. - Copy image and OCR text. - OCR availability indicators. -
Resume last page.

### Phase 3 --- ChatGPT Integration

Deliver: - Project URL settings. - Editable prompt. - Prompt
snapshots. - Open Project action. - Copy prompt. - Copy image/text. -
Combined clipboard attempt with reliable fallback.

### Phase 4 --- Learning Content & AI History

Deliver: - AI reading sessions per page. - Conversation URL storage. -
Multiple sessions per page. - Saved ChatGPT responses. - Personal
notes. - Content history.

### Phase 5 --- Reading Progress

Deliver: - Page statuses. - Mark Read. - Pending page list. - First
pending page. - Reading sessions and active time. - Resume Reading.

### Phase 6 --- Dashboard & Analytics

Deliver: - Daily summary. - Weekly/monthly analytics. - Reading-time
reports. - Pending newspaper list. - Progress charts.

------------------------------------------------------------------------

## 14. Acceptance Criteria

Version 1.0 should not be considered complete until the following
scenarios work.

### Upload acceptance

-   User can select a PDF from an arbitrary accessible local folder
    using Browse.
-   User can drag and drop a PDF.
-   User can paste a PDF when the browser exposes it through clipboard
    APIs.
-   If clipboard paste is unsupported, the UI gives a clear fallback.
-   User can import a valid direct PDF URL.
-   User can add multiple PDFs to the same newspaper date.
-   Duplicate file detection works using file checksum.
-   Upload status and processing status are distinguishable.
-   A failed OCR job does not destroy the original PDF.

### Reader acceptance

-   All pages of a PDF are listed.
-   User can open pages one by one.
-   Previous/Next and direct page navigation work.
-   Page image is readable and zoomable.
-   Copy Image works where supported and has a fallback.
-   Copy Text copies available OCR text.
-   Current page and reading status are visually distinct.

### ChatGPT acceptance

-   User can save and edit the Project URL.
-   User can save and edit the default prompt.
-   ChatGPT action opens the configured URL.
-   Prompt can be copied.
-   Page image can be copied where supported.
-   Combined text/image clipboard behaviour is tested in target
    browsers.
-   Fallback separate copy actions are available.
-   The UI never falsely claims that content was pasted or submitted
    automatically.

### Learning history acceptance

-   User can save a ChatGPT response against the correct page.
-   User can save personal notes separately.
-   User can save a conversation URL.
-   User can open saved content later without ChatGPT.
-   User can open the original conversation link where available.
-   Multiple AI sessions can exist for one page.
-   New sessions do not overwrite old sessions.

### Reading progress acceptance

-   User can mark a page Completed.
-   Completed status persists after refresh/relogin.
-   Pending pages can be identified.
-   Skipped pages are not incorrectly counted as completed.
-   Resume Reading opens the last saved page.
-   Dashboard counts match the underlying page records.

### Dashboard acceptance

-   Total PDFs and pages are correct.
-   Completed and pending counts are correct.
-   Date-level progress includes all PDFs for that date.
-   Weekly/monthly charts use consistent date and timezone rules.
-   Multiple PDFs on one date do not double-count pages.

------------------------------------------------------------------------

## 15. Testing Strategy

Use the dedicated TEST database only for automated integration tests.

Recommended test groups: - Upload validation tests. - Duplicate checksum
tests. - Multiple PDFs per date tests. - PDF page-count and page-record
tests. - OCR status tests. - Page navigation API tests. - Clipboard
behaviour in browser end-to-end tests. - ChatGPT configuration tests. -
AI session and conversation URL tests. - Multiple saved content tests. -
Reading progress state-transition tests. - Dashboard aggregate tests. -
Reading session duration tests.

Run the existing project test commands and the relevant new module
tests. Run Alembic migrations against the dedicated test database before
integration tests. Do not run live Google Drive E2E tests as part of
this feature's routine test suite.

Browser testing should include the supported desktop browsers and
operating systems, especially for: - File picker. - Drag/drop. -
Clipboard file paste. - Clipboard image writing. - Combined text + image
clipboard. - Popup/new-tab behaviour.

------------------------------------------------------------------------

## 16. Important Product Decisions & Open Questions

The following are the recommended Version 1.0 defaults. They should be
confirmed before implementation if the owner wants different behaviour.

  Decision               Recommended default
  ---------------------- --------------------------------------------------
  Upload methods         Browse + Drag & Drop + Paste + direct PDF URL
  Same date              Multiple PDFs allowed
  Reader                 Individual page workspace
  Page copy              Separate Image and OCR Text actions
  ChatGPT                Manual Project-based workflow
  Prompt                 Editable default prompt and saved snapshot
  Combined clipboard     Attempt text + image, always provide fallback
  Response storage       Manual paste into platform
  Conversation history   Save conversation URL per AI session
  Page sessions          Multiple sessions per page
  Reading status         Page-level
  Resume                 Last opened page per PDF
  Dashboard              Daily, weekly, monthly
  Future AI              Keep API integration as a separate future module
  Architecture           Existing modular monolith
  Production data        PostgreSQL; no Excel bridge

### Important distinction

The platform can reliably store the ChatGPT response and the
conversation URL that the user supplies. It cannot guarantee that the
ChatGPT Project URL will reopen the exact conversation. The exact
conversation URL is the reference required for that purpose.

Likewise, browser clipboard support must be tested. The product should
make the combined image+prompt action convenient, but must not promise
universal automatic paste into ChatGPT.

------------------------------------------------------------------------

## 17. Final System Flow

``` text
Newspaper Date
    |
    +--> Upload one or more PDFs
             |
             +--> Validate and store original PDF
             |
             +--> Generate PDF metadata and page records
                        |
                        +--> Page 1
                        +--> Page 2
                        +--> Page N
                                |
                                +--> View original page
                                +--> Copy image
                                +--> Copy OCR text
                                +--> Prepare prompt + page for ChatGPT
                                             |
                                             +--> Open configured ChatGPT Project
                                             +--> User pastes and studies
                                             +--> User saves conversation URL
                                             +--> User pastes response into platform
                                                        |
                                                        +--> AI session history
                                                        +--> Saved learning content
                                                        +--> Personal notes
                                                        +--> Page reading progress
                                                                  |
                                                                  +--> Daily dashboard
                                                                  +--> Weekly/monthly analytics
                                                                  +--> Pending pages
                                                                  +--> Resume reading
```

## 18. Final Recommendation

Build this as a **Newspaper Reading & Learning Management Platform**,
not as a basic PDF upload tool.

The most important design decision is to make the Page the central
learning unit. Every relevant action should be traceable to the page:

-   The original PDF page.
-   Its OCR text.
-   Its reading status.
-   Its AI sessions.
-   Its ChatGPT conversation link.
-   Its saved explanations.
-   Its personal notes.
-   Its reading-time history.

This gives the platform a durable learning history. The user can return
after several days, reopen the same newspaper page, read the previously
saved explanation, revisit the relevant ChatGPT conversation, and
continue learning without losing context.

**Implementation rule:** First audit the existing The Hindu Platform
models and services, then extend the existing schema through Alembic
migrations. Preserve the current ingestion/UAT pipeline and existing
article relationships. Implement the modules incrementally, with the
dedicated TEST database and automated tests as the safety boundary.
