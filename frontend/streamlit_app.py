from datetime import date
from io import BytesIO
import base64
from pathlib import Path
import json
import requests
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="The Hindu Reader", page_icon="📰", layout="wide", initial_sidebar_state="expanded")
try:
    API = st.secrets.get("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
except st.errors.StreamlitSecretNotFoundError:
    API = "http://127.0.0.1:8000"

st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');
:root{--ink:#202b36;--muted:#596879;--paper:#f7f5f0;--accent:#a95432;--line:#e2ddd3;--button:#263442;--button-hover:#3a4b5c;}
html,body,.stApp{background:var(--paper)!important;color:var(--ink)!important;font-family:'DM Sans',sans-serif}
.stApp{color-scheme:light}
.block-container{padding-top:1.7rem;max-width:1440px}
/* Sidebar: light text on dark surface, with readable selected navigation. */
[data-testid="stSidebar"]{background:#202b36!important}
[data-testid="stSidebar"] *{color:#f6f2ea!important}
[data-testid="stSidebar"] [data-testid="stRadio"] label{color:#f6f2ea!important}
[data-testid="stSidebar"] [data-testid="stRadio"] [aria-checked="true"]{background:#394a5b!important;border-radius:8px}
[data-testid="stSidebar"] [data-testid="stButton"] button{background:#f7f5f0!important;color:#202b36!important;border:1px solid #d7d0c5!important}
.hero{padding:1.4rem 1.6rem;border:1px solid var(--line);border-radius:18px;background:linear-gradient(120deg,#fffdf8,#f0e9dc);margin-bottom:1rem}
.hero h1{font-family:'Playfair Display',serif;font-size:2.15rem;margin:0;color:#202b36!important}
.hero p{color:#596879!important;margin:.35rem 0 0}
.metric{background:#fff;border:1px solid var(--line);padding:1rem 1.1rem;border-radius:14px;min-height:104px}
.metric-label{font-size:.82rem;color:#596879!important}.metric-value{font-size:1.8rem;font-weight:700;color:#202b36!important;margin-top:.25rem}
.panel{background:#fff;border:1px solid var(--line);padding:1rem 1.2rem;border-radius:14px;margin:.6rem 0}
.small-muted{color:#596879!important;font-size:.88rem}
/* Make every native Streamlit action button high-contrast and consistent. */
div[data-testid="stButton"] button,
div[data-testid="stFormSubmitButton"] button,
div[data-testid="stDownloadButton"] button,
div[data-testid="stLinkButton"] a,
.stApp button[kind="secondary"],
.stApp button[kind="primary"]{
  background:#263442!important;color:#ffffff!important;border:1px solid #263442!important;
  border-radius:10px!important;font-weight:650!important;opacity:1!important;
  box-shadow:0 1px 2px rgba(20,30,40,.10)!important;
}
div[data-testid="stButton"] button *,
div[data-testid="stFormSubmitButton"] button *,
div[data-testid="stDownloadButton"] button *,
div[data-testid="stLinkButton"] a *{color:#ffffff!important;fill:#ffffff!important}
div[data-testid="stButton"] button:hover,
div[data-testid="stFormSubmitButton"] button:hover,
div[data-testid="stDownloadButton"] button:hover,
div[data-testid="stLinkButton"] a:hover,
.stApp button[kind="secondary"]:hover,
.stApp button[kind="primary"]:hover{background:#3a4b5c!important;border-color:#3a4b5c!important;color:#fff!important}
div[data-testid="stButton"] button:focus,
div[data-testid="stFormSubmitButton"] button:focus,
div[data-testid="stDownloadButton"] button:focus,
div[data-testid="stLinkButton"] a:focus{outline:3px solid #d39a75!important;outline-offset:2px!important}
div[data-testid="stButton"] button:disabled,
div[data-testid="stFormSubmitButton"] button:disabled{background:#687684!important;color:#fff!important;opacity:.8!important}
/* Main content text and form controls always use dark text on light backgrounds. */
[data-testid="stAppViewContainer"] .stMarkdown,
[data-testid="stAppViewContainer"] .stMarkdown p,
[data-testid="stAppViewContainer"] .stMarkdown li,
[data-testid="stAppViewContainer"] label,
[data-testid="stAppViewContainer"] [data-testid="stCaptionContainer"],
[data-testid="stAppViewContainer"] [data-testid="stWidgetLabel"]{color:#263442!important}
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stNumberInput"] input,
[data-testid="stDateInput"] input,
[data-testid="stSelectbox"] div[data-baseweb="select"]>div,
[data-testid="stMultiSelect"] div[data-baseweb="select"]>div{
  background:#ffffff!important;color:#202b36!important;border-color:#c9c2b7!important;
}
[data-testid="stTextInput"] input::placeholder,
[data-testid="stTextArea"] textarea::placeholder{color:#788493!important;opacity:1!important}
[data-testid="stFileUploader"]{background:#fff!important;color:#263442!important;border:1px dashed #c9bca9;border-radius:14px;padding:.7rem}
[data-testid="stFileUploader"] *{color:#263442!important}
[data-testid="stAlert"]{color:#263442!important}
[data-testid="stExpander"]{background:#fff!important;border:1px solid #d8e0e5!important;border-radius:10px!important}
[data-testid="stExpander"] details > summary{background:#eaf0f3!important;border-radius:9px!important}
[data-testid="stExpander"] summary,[data-testid="stExpander"] summary *{color:#172b3a!important;font-weight:650!important}
[data-testid="stExpander"] details > div{background:#fff!important;color:#263442!important}
/* Reading progress bars use a clear green fill with a pale track. */
div[data-testid="stProgress"] > div{background:#e5ece7!important}
div[data-testid="stProgress"] div[role="progressbar"] > div{background:#26965b!important}
div[data-testid="stProgress"] [role="progressbar"]{background:#e5ece7!important}
hr{border-color:#e2ddd3!important}
</style>""", unsafe_allow_html=True)


def api(method, path, **kwargs):
    try:
        r = requests.request(method, API + path, timeout=180, **kwargs)
        if not r.ok:
            try: detail = r.json().get("detail", r.text)
            except Exception: detail = r.text
            st.error(str(detail)); return None
        if r.status_code == 204: return {}
        return r.json() if "application/json" in r.headers.get("content-type", "") else r.content
    except requests.exceptions.ConnectionError:
        st.error("Backend चालू नहीं है। पहले run_backend.bat चलाएँ, फिर Streamlit खोलें।")
    except requests.exceptions.RequestException as e:
        st.error(f"API request failed: {e}")
    return None


def hero(title, subtitle):
    st.markdown(f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)


def metric(label, value):
    st.markdown(f'<div class="metric"><div class="metric-label">{label}</div><div class="metric-value">{value}</div></div>', unsafe_allow_html=True)


def copy_button(label, value, key):
    safe = value.replace("\\", "\\\\").replace("`", "\\`").replace("${", "\\${")
    html = f'''<button id="{key}" style="border:1px solid #d8d0c3;background:#fff;border-radius:9px;padding:8px 12px;cursor:pointer;font-weight:600">{label}</button>
    <script>document.getElementById('{key}').addEventListener('click',async()=>{{try{{await navigator.clipboard.writeText(`{safe}`);document.getElementById('{key}').innerText='Copied';}}catch(e){{document.getElementById('{key}').innerText='Copy unavailable';}}}});</script>'''
    components.html(html, height=42)


def copy_page_and_prompt_widget(image_bytes, prompt_text, chatgpt_url):
    """Copy the page image and study prompt using separate clipboard formats/actions."""
    image_b64 = base64.b64encode(image_bytes).decode("ascii")
    prompt_js = json.dumps(prompt_text, ensure_ascii=False)
    url_js = json.dumps(chatgpt_url or "", ensure_ascii=False)
    html = f'''
    <div style="display:flex;gap:8px;flex-wrap:wrap;font-family:Arial,sans-serif">
      <button id="copy-page-image" style="border:0;background:#a95432;color:white;border-radius:9px;padding:10px 14px;font-weight:700;cursor:pointer">Copy Page Image</button>
      <button id="copy-study-prompt" style="border:1px solid #d8d0c3;background:#fff;color:#263442;border-radius:9px;padding:10px 14px;font-weight:700;cursor:pointer">Copy Study Prompt</button>
      <button id="open-chatgpt" style="border:1px solid #d8d0c3;background:#fff;color:#263442;border-radius:9px;padding:10px 14px;font-weight:700;cursor:pointer">Open ChatGPT Project ↗</button>
      <a id="download-page-image" download="newspaper-page.png" style="display:inline-block;border:1px solid #d8d0c3;background:#fff;color:#263442;border-radius:9px;padding:10px 14px;font-weight:700;text-decoration:none">Download Page Image</a>
    </div>
    <div id="clip-status" style="font:12px Arial,sans-serif;color:#64748b;margin-top:7px">Step 1: Copy Page Image. Step 2: paste the image in ChatGPT. Step 3: copy and paste the study prompt.</div>
    <script>
      const imageData = "data:image/jpeg;base64,{image_b64}";
      const promptText = {prompt_js};
      const chatUrl = {url_js};
      const status = document.getElementById('clip-status');
      const imageButton = document.getElementById('copy-page-image');
      const promptButton = document.getElementById('copy-study-prompt');
      const downloadLink = document.getElementById('download-page-image');
      downloadLink.href = imageData;

      async function clipboardApi() {{
        // Streamlit renders this widget in an iframe. Prefer the parent window's
        // clipboard API, then fall back to the component frame's API.
        const candidates = [window.parent, window];
        for (const w of candidates) {{
          try {{
            if (w.navigator && w.navigator.clipboard) return {{clipboard:w.navigator.clipboard, ClipboardItem:w.ClipboardItem || window.ClipboardItem}};
          }} catch (e) {{ /* try the next context */ }}
        }}
        throw new Error('Clipboard API unavailable. Use Download Page Image instead.');
      }}

      imageButton.addEventListener('click', async () => {{
        imageButton.disabled = true;
        try {{
          const image = new Image();
          image.src = imageData;
          await image.decode();
          const canvas = document.createElement('canvas');
          canvas.width = image.naturalWidth;
          canvas.height = image.naturalHeight;
          const ctx = canvas.getContext('2d');
          if (!ctx) throw new Error('Could not create image canvas.');
          ctx.drawImage(image, 0, 0);
          const pngBlob = await new Promise((resolve, reject) => canvas.toBlob(blob => blob ? resolve(blob) : reject(new Error('Could not prepare PNG image.')), 'image/png'));
          const api = await clipboardApi();
          if (!api.ClipboardItem || !api.clipboard.write) throw new Error('This browser does not support image clipboard writing.');
          // Write image/png ONLY. Some paste targets select text/plain when both
          // image/png and text/plain are offered in the same ClipboardItem.
          const item = new api.ClipboardItem({{'image/png': pngBlob}});
          await api.clipboard.write([item]);
          status.textContent = 'Page image copied. Open ChatGPT and press Ctrl+V to paste the image. Then use Copy Study Prompt.';
          imageButton.textContent = 'Image Copied ✓';
        }} catch (error) {{
          status.textContent = 'Image copy failed: ' + (error && error.message ? error.message : String(error)) + ' Use Download Page Image, then attach it in ChatGPT.';
        }} finally {{ imageButton.disabled = false; }}
      }});

      promptButton.addEventListener('click', async () => {{
        try {{
          const api = await clipboardApi();
          if (!api.clipboard.writeText) throw new Error('Text clipboard writing is unavailable.');
          await api.clipboard.writeText(promptText);
          status.textContent = 'Study prompt copied. Paste it into the same ChatGPT conversation after the page image.';
          promptButton.textContent = 'Prompt Copied ✓';
        }} catch (error) {{
          status.textContent = 'Prompt copy failed: ' + (error && error.message ? error.message : String(error)) + '. You can select and copy the prompt from the expander below.';
        }}
      }});

      document.getElementById('open-chatgpt').addEventListener('click', () => {{
        if (!chatUrl) {{ status.textContent = 'Add your ChatGPT Project URL in Settings first.'; return; }}
        window.open(chatUrl, '_blank', 'noopener,noreferrer');
      }});
    </script>
    '''
    components.html(html, height=100, scrolling=False)


def pdf_upload_widget(api_url, issue_date, publication, edition):
    """Upload PDF and browser-rendered JPEG pages using Mozilla PDF.js."""
    html = r'''<!doctype html>
<html><head><meta charset="utf-8">
<script src="https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js"></script>
<style>
body{font-family:Arial,sans-serif;color:#263442;margin:0;background:#fff}
.wrap{border:1px solid #e6e0d6;border-radius:14px;padding:16px;background:#fff}
input[type=file]{width:100%;padding:12px;border:1px dashed #b9aa96;border-radius:10px;box-sizing:border-box}
button{margin-top:12px;background:#a95432;color:#fff;border:0;border-radius:9px;padding:11px 18px;font-weight:700;cursor:pointer}
button:disabled{opacity:.55;cursor:wait}
#status{margin-top:12px;font-size:14px;line-height:1.5;white-space:pre-wrap}
#bar{height:8px;background:#eee9e1;border-radius:10px;margin-top:10px;overflow:hidden;display:none}
#fill{height:100%;width:0;background:#54846a;transition:width .2s}
.muted{font-size:12px;color:#718096;margin-top:8px}
</style></head><body>
<div class="wrap">
  <input id="pdfFile" type="file" accept="application/pdf,.pdf">
  <button id="uploadBtn" type="button">Upload PDF and prepare page images</button>
  <div id="bar"><div id="fill"></div></div>
  <div id="status">Choose a newspaper PDF. Your browser will render each page; the backend will save the original PDF and the page images.</div>
  <div class="muted">PDF rendering runs in your browser using Mozilla PDF.js. No OCR or automatic article extraction is performed.</div>
</div>
<script>
const API_URL = __API_URL__;
const ISSUE_DATE = __ISSUE_DATE__;
const PUBLICATION = __PUBLICATION__;
const EDITION = __EDITION__;
const PDFJS_VERSION = '3.11.174';
const input = document.getElementById('pdfFile');
const button = document.getElementById('uploadBtn');
const statusBox = document.getElementById('status');
const bar = document.getElementById('bar');
const fill = document.getElementById('fill');
function status(message){statusBox.textContent=message;}
function progress(value){bar.style.display='block';fill.style.width=Math.max(0,Math.min(100,value))+'%';}
function blobFromCanvas(canvas){return new Promise((resolve,reject)=>canvas.toBlob(b=>b?resolve(b):reject(new Error('Could not create page image.')),'image/jpeg',0.86));}
button.addEventListener('click', async ()=>{
  const file=input.files && input.files[0];
  if(!file){status('Please choose a PDF file first.');return;}
  if(!file.name.toLowerCase().endsWith('.pdf')){status('Please select a PDF file.');return;}
  if(!window.pdfjsLib){status('PDF.js could not load. Check your internet connection and reload this page.');return;}
  button.disabled=true; input.disabled=true; progress(0);
  try{
    pdfjsLib.GlobalWorkerOptions.workerSrc=`https://cdnjs.cloudflare.com/ajax/libs/pdf.js/${PDFJS_VERSION}/pdf.worker.min.js`;
    status('Reading PDF in your browser...');
    const bytes=new Uint8Array(await file.arrayBuffer());
    const pdf=await pdfjsLib.getDocument({data:bytes}).promise;
    if(pdf.numPages<1) throw new Error('The PDF has no pages.');
    if(pdf.numPages>500) throw new Error('This version supports up to 500 pages per PDF.');
    const form=new FormData();
    form.append('file',file,file.name);
    form.append('newspaper_date',ISSUE_DATE);
    form.append('publication',PUBLICATION);
    form.append('edition',EDITION);
    const scale=130/72;
    for(let pageNo=1;pageNo<=pdf.numPages;pageNo++){
      status(`Rendering page ${pageNo} of ${pdf.numPages}...`);
      const page=await pdf.getPage(pageNo);
      const viewport=page.getViewport({scale});
      const canvas=document.createElement('canvas');
      const context=canvas.getContext('2d',{alpha:false});
      canvas.width=Math.ceil(viewport.width); canvas.height=Math.ceil(viewport.height);
      await page.render({canvasContext:context,viewport}).promise;
      const blob=await blobFromCanvas(canvas);
      form.append('page_images',blob,`page_${String(pageNo).padStart(4,'0')}.jpg`);
      canvas.width=1; canvas.height=1;
      page.cleanup();
      progress((pageNo/pdf.numPages)*65);
    }
    status(`Rendered ${pdf.numPages} pages. Saving PDF and images to your local library...`);
    const response=await fetch(API_URL+'/api/pdfs',{method:'POST',body:form});
    const payload=await response.json().catch(()=>({detail:'The server returned an unreadable response.'}));
    if(!response.ok) throw new Error(payload.detail || `Upload failed (${response.status}).`);
    progress(100);
    status(`Upload successful!\n${payload.original_filename}\n${payload.page_count} pages saved.\n\nReturn to Streamlit and click “Refresh library” to see your newspaper.`);
  }catch(error){
    status('Upload failed: '+(error && error.message ? error.message : String(error)));
  }finally{
    button.disabled=false; input.disabled=false;
  }
});
</script></body></html>'''
    replacements = {
        "__API_URL__": json.dumps(api_url),
        "__ISSUE_DATE__": json.dumps(issue_date),
        "__PUBLICATION__": json.dumps(publication),
        "__EDITION__": json.dumps(edition),
    }
    for marker, value in replacements.items():
        html = html.replace(marker, value)
    return html

if "page_id" not in st.session_state: st.session_state.page_id = None
if "pdf_id" not in st.session_state: st.session_state.pdf_id = None


def open_pdf_in_library(pdf_id):
    st.session_state.pdf_id = pdf_id
    st.session_state.page_id = None
    st.session_state.nav_page = "Newspaper Library"


def open_page_reader(page_id):
    st.session_state.page_id = page_id
    st.session_state.nav_page = "Page Reader"


def show_library():
    st.session_state.page_id = None
    st.session_state.nav_page = "Newspaper Library"


def set_reader_page(page_id):
    st.session_state.page_id = page_id
    st.session_state.nav_page = "Page Reader"

with st.sidebar:
    st.markdown("<div style='font-family:Playfair Display,serif;font-size:1.45rem;font-weight:700;padding:.5rem 0'>📰 The Hindu Reader</div><div style='font-size:.8rem;color:#c8c3b9'>READ · UNDERSTAND · REVISE</div>", unsafe_allow_html=True)
    st.divider()
    nav_options = ["Dashboard", "Newspaper Library", "Upload Newspaper", "ChatGPT Settings"]
    if st.session_state.get("page_id"):
        nav_options.append("Page Reader")
    if st.session_state.get("nav_page", "Dashboard") not in nav_options:
        st.session_state.nav_page = "Dashboard"
    page = st.radio("Navigation", nav_options, key="nav_page", label_visibility="collapsed")
    st.divider()
    st.caption("Personal reading workspace · v1.5")

if page == "Page Reader" and st.session_state.page_id:
    st.button("← Back to library", on_click=show_library)
    detail = api("GET", f"/api/pages/{st.session_state.page_id}")
    if detail:
        hero(f"Page {detail['page_number']}", f"{detail['filename']}  ·  {detail['date']}  ·  {detail['status'].replace('_',' ').title()}")
        st.link_button("Open original PDF in browser ↗", f"{API}/api/pdfs/{detail['pdf_id']}/file")
        pdf_nav = api("GET", f"/api/pdfs/{detail['pdf_id']}")
        if pdf_nav:
            page_ids = [x["id"] for x in pdf_nav["pages"]]
            current_idx = page_ids.index(detail["id"])
            nav_prev, nav_info, nav_next = st.columns([1, 2, 1])
            with nav_prev:
                if current_idx > 0:
                    st.button("← Previous page", use_container_width=True, on_click=set_reader_page, args=(page_ids[current_idx-1],))
            with nav_info: st.markdown(f"<div style='text-align:center;padding:.45rem'>Page {current_idx+1} of {len(page_ids)}</div>", unsafe_allow_html=True)
            with nav_next:
                if current_idx < len(page_ids)-1:
                    st.button("Next page →", use_container_width=True, on_click=set_reader_page, args=(page_ids[current_idx+1],))
        left, right = st.columns([1.25, 1], gap="large")
        with left:
            img = api("GET", f"/api/pages/{detail['id']}/image")
            if img:
                st.image(BytesIO(img), use_container_width=True, caption=f"Original PDF page {detail['page_number']}")
                st.download_button("Download page image", data=img, file_name=f"page_{detail['page_number']}.jpg", mime="image/jpeg", use_container_width=True)
            st.caption("Page image is rendered from the original PDF. No OCR is performed.")
        with right:
            st.subheader("Articles on this page")
            if detail["articles"]:
                for idx, article in enumerate(detail["articles"], 1):
                    with st.expander(f"{idx}. {article['heading']}  ·  {'Content saved' if article['contents'] else 'Content pending'}", expanded=(idx==1)):
                        st.markdown("**Article heading**")
                        new_heading = st.text_input("Heading", value=article["heading"], key=f"head_{article['id']}")
                        article_text = st.text_area("Original article text (optional)", value=article.get("article_text") or "", height=100, key=f"text_{article['id']}")
                        if st.button("Update article", key=f"update_{article['id']}"):
                            if api("PUT", f"/api/articles/{article['id']}", json={"heading":new_heading,"article_text":article_text}) is not None: st.success("Article updated"); st.rerun()
                        if article["contents"]:
                            st.markdown("**Previously saved learning content**")
                            for c in article["contents"]:
                                with st.container(border=True):
                                    st.caption(f"{c['content_type']} · {c['created_at'][:16].replace('T',' ')}")
                                    st.markdown(c["content"])
                        st.markdown("**Save new ChatGPT response**")
                        new_content = st.text_area("Paste ChatGPT's explanation here", height=170, key=f"content_{article['id']}", placeholder="Paste the complete explanation...")
                        ctype = st.selectbox("Content type", ["ai_explanation", "important_points", "revision_note", "personal_note", "question"], key=f"type_{article['id']}")
                        if st.button("Save content", type="primary", key=f"save_{article['id']}"):
                            if not new_content.strip(): st.warning("Please paste content before saving.")
                            elif api("POST", f"/api/articles/{article['id']}/contents", json={"content":new_content,"content_type":ctype}) is not None: st.success("Content saved. Page progress updated."); st.rerun()
            else:
                st.info("इस page पर अभी कोई article नहीं जोड़ा गया है। नीचे से पहला article जोड़ें।")
            with st.form("add_article_form", clear_on_submit=True):
                st.markdown("**Add an article**")
                heading = st.text_input("Article heading", placeholder="Enter the newspaper article heading")
                article_text = st.text_area("Article text (optional)", placeholder="You can paste/type the article text if useful", height=100)
                submitted = st.form_submit_button("＋ Add article", type="primary")
                if submitted:
                    if not heading.strip(): st.warning("Article heading is required.")
                    elif api("POST", f"/api/pages/{detail['id']}/articles", json={"heading":heading,"article_text":article_text}) is not None: st.success("Article added"); st.rerun()
            if not detail["articles"]:
                st.divider()
                if detail["has_no_articles"]:
                    st.success("This page is marked as having no articles.")
                    if st.button("Change page to article page"):
                        api("POST", f"/api/pages/{detail['id']}/no-articles", json={"has_no_articles":False}); st.rerun()
                else:
                    if st.button("Mark: No articles on this page"):
                        api("POST", f"/api/pages/{detail['id']}/no-articles", json={"has_no_articles":True}); st.rerun()
            settings = api("GET", "/api/settings") or {}
            st.divider(); st.subheader("Study with ChatGPT")
            prompt = settings.get("default_prompt", "")
            article_context = "\n\n".join(
                f"Article {idx}: {article['heading']}\n{article.get('article_text') or '(Article text not entered; use the attached newspaper page image.)'}"
                for idx, article in enumerate(detail["articles"], start=1)
            ) or "No article headings have been entered for this page. Read the attached page image and identify its important news content."
            complete_input = (
                f"{prompt}\n\nNewspaper: The Hindu\nDate: {detail['date']}\n"
                f"PDF: {detail['filename']}\nPage: {detail['page_number']}\n\n"
                f"Articles entered for this page:\n{article_context}\n\n"
                "Please study the attached full newspaper page image and follow the instructions above."
            )
            copy_page_and_prompt_widget(img if img else b"", complete_input, settings.get("chatgpt_project_url", "")) if img else st.warning("Page image is not available, so combined image-and-prompt copy is unavailable.")
            with st.expander("View / copy prompt separately"):
                st.code(complete_input, language="text")
            st.caption("Copy the page image first and paste it into ChatGPT. Then copy the study prompt and paste it as the next message. If image clipboard access is blocked, download the page image and attach it in ChatGPT.")
        st.stop()

if page == "Dashboard":
    hero("Your reading desk", "A clear view of your newspaper collection and what remains to be studied.")
    data = api("GET", "/api/dashboard")
    if data:
        cols = st.columns(5)
        for col, label, val in zip(cols, ["Newspaper dates", "Total PDFs", "Total pages", "Pages completed", "Pages pending"], [data["total_newspapers"],data["total_pdfs"],data["total_pages"],data["completed_pages"],data["pending_pages"]]):
            with col: metric(label, val)
        st.markdown("### Overall progress")
        st.progress(data["progress_percent"] / 100, text=f"{data['progress_percent']}% completed")
        if data["total_pages"] == 0: st.info("Your library is empty. Upload your first newspaper PDF to get started.")
        st.markdown("### Newspaper-wise reading progress")
        pdf_progress = data.get("pdf_progress", [])
        if not pdf_progress:
            st.info("Upload a newspaper PDF to start tracking its reading progress.")
        for pdf in pdf_progress:
            with st.container(border=True):
                head_left, head_right = st.columns([4, 1])
                with head_left:
                    st.markdown(f"**{pdf['filename']}**")
                    st.caption(f"{pdf['date']} · {pdf['completed_pages']} of {pdf['total_pages']} pages read · {pdf['pending_pages']} pending")
                with head_right:
                    st.markdown(f"<div style='text-align:right;color:#21834f;font-weight:750;padding-top:.35rem'>{pdf['progress_percent']}%</div>", unsafe_allow_html=True)
                st.progress(pdf['progress_percent'] / 100, text=f"{pdf['completed_pages']} / {pdf['total_pages']} pages completed")
                st.button("Open PDF pages", key=f"progress_open_{pdf['pdf_id']}", on_click=open_pdf_in_library, args=(pdf["pdf_id"],))
        st.markdown("### Pending pages")
        if not data["incomplete_newspapers"]:
            st.success("All pages are completed. Great work!")
        for day in data["incomplete_newspapers"]:
            pending_count = sum(len(x["pending_pages"]) for x in day["pdfs"])
            with st.expander(f"📅 {day['date']}  ·  {pending_count} pending pages", expanded=True):
                for pdf in day["pdfs"]:
                    st.markdown(f"**{pdf['filename']}**")
                    st.caption("Pending page numbers: " + ", ".join(map(str,pdf["pending_pages"])))
                    st.button("Open pending PDF pages", key=f"dash_{pdf['pdf_id']}", on_click=open_pdf_in_library, args=(pdf["pdf_id"],))
        if data["no_article_pages"]: st.caption(f"{data['no_article_pages']} page(s) explicitly marked as having no articles are counted as completed.")

elif page == "Upload Newspaper":
    hero("Add a newspaper", "Upload the original PDF. Your browser renders every page into an image; article entry remains manual.")
    col1, col2 = st.columns(2)
    with col1:
        issue_date = st.date_input("Newspaper date (printed date)", value=date.today())
        publication = st.text_input("Newspaper / publication", value="The Hindu")
    with col2:
        edition = st.text_input("Edition / section (optional)", placeholder="e.g. Ahmedabad, Editorial, Supplement")
        st.caption("The printed newspaper date is saved, not the upload date.")
    components.html(
        pdf_upload_widget(API, issue_date.isoformat(), publication, edition),
        height=250,
        scrolling=False,
    )
    if st.button("Refresh library", type="primary", use_container_width=True):
        st.rerun()
    st.markdown("#### Upload notes")
    st.markdown("- PDF.js runs in your browser; the backend no longer imports PyMuPDF or loads its native Windows DLL.\n- The original PDF and all rendered page images are saved locally.\n- Multiple PDFs can share the same newspaper date.\n- Exact duplicate PDFs are rejected.\n- No OCR or automatic article detection is run.")

elif page == "Newspaper Library":
    hero("Newspaper library", "Choose a newspaper date, then open any PDF and work through its pages.")
    dates = api("GET", "/api/dates") or []
    if not dates: st.info("No newspapers yet. Use Upload Newspaper to add your first PDF.")
    else:
        options = [x["date"] for x in dates]
        chosen = st.selectbox("Select newspaper date", options)
        for d in dates:
            if d["date"] == chosen: st.caption(f"{d['pdf_count']} PDF(s) · {d['page_count']} total pages")
        # Fetch list for date using date query endpoint
        records = api("GET", f"/api/newspapers?newspaper_date={chosen}") or []
        for pdf in records:
            with st.container(border=True):
                c1,c2,c3 = st.columns([4,1,1])
                c1.markdown(f"**{pdf['filename']}**")
                c1.caption(f"{pdf['publication']} · {pdf.get('edition') or 'No edition'} · {pdf['page_count']} pages")
                c2.metric("Pages", pdf["page_count"])
                c3.button("Open reader", key=f"open_{pdf['id']}", on_click=open_pdf_in_library, args=(pdf["id"],))
        if st.session_state.get("pdf_id"):
            pdf = api("GET", f"/api/pdfs/{st.session_state.pdf_id}")
            if pdf:
                st.divider(); st.subheader(f"{pdf['filename']} · Page list")
                pages = pdf["pages"]
                cols = st.columns(5)
                for i,p in enumerate(pages):
                    with cols[i%5]:
                        icon = "✓" if p["status"]=="completed" else ("◐" if p["status"]=="in_progress" else "○")
                        st.button(f"{icon} Page {p['page_number']}", key=f"pg_{p['id']}", use_container_width=True, on_click=open_page_reader, args=(p["id"],))
                        st.caption(f"{p['article_count']} article(s) · {p['status'].replace('_',' ')}")

elif page == "ChatGPT Settings":
    hero("Study preferences", "Configure your ChatGPT Project link and the prompt used when preparing an article for study.")
    settings = api("GET", "/api/settings") or {}
    with st.form("settings_form"):
        url = st.text_input("ChatGPT Project URL", value=settings.get("chatgpt_project_url", ""), placeholder="https://chatgpt.com/g/...")
        prompt = st.text_area("Default study prompt", value=settings.get("default_prompt", ""), height=230)
        saved = st.form_submit_button("Save settings", type="primary")
        if saved:
            if url and not (url.startswith("https://chatgpt.com/") or url.startswith("https://chat.openai.com/")):
                st.warning("Please enter a valid ChatGPT URL, or leave it blank.")
            elif api("PUT", "/api/settings", json={"chatgpt_project_url":url,"default_prompt":prompt}) is not None: st.success("Settings saved.")
    st.info("ChatGPT remains a manual workflow: this app prepares the prompt and opens your Project. You attach/paste the page and submit it yourself, then paste the response back into the article.")
