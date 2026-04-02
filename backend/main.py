import os
import sqlite3
import uuid
import json
from datetime import datetime
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from .nlp_engine import parse_pdf_native, extract_key_metrics, summarize_text
from .rag_engine import add_document_chunks, query_rag, rewrite_summary_as_bullets

app = FastAPI(title="ALIDA Enterprise Backend API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_FILE = "/app/alida_v3.db" if os.environ.get("PYTHONUNBUFFERED") else "alida_v3.db"

def init_db():
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS documents (
                id TEXT PRIMARY KEY,
                filename TEXT,
                summary TEXT,
                status TEXT,
                deadline_str TEXT,
                metadata TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
init_db()

@app.get("/api/documents")
async def get_documents():
    with sqlite3.connect(DB_FILE) as conn:
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute("SELECT * FROM documents ORDER BY created_at DESC")
        # Don't send full metadata JSON to standard dashboard to save bandwidth
        docs = []
        for row in cur.fetchall():
            d = dict(row)
            try:
                meta = json.loads(d['metadata'])
                d['metadata_basic'] = f"Entities: {len(meta.get('organizations', []))+len(meta.get('persons', []))} | Dates: {len(meta.get('dates_found', []))}"
            except:
                d['metadata_basic'] = d['metadata']
            docs.append(d)
    return JSONResponse(content={"documents": docs})

@app.get("/api/document/{doc_id}")
async def get_document_details(doc_id: str):
    with sqlite3.connect(DB_FILE) as conn:
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute("SELECT * FROM documents WHERE id = ?", (doc_id,))
        row = cur.fetchone()
        if not row:
            return JSONResponse(status_code=404, content={"error": "Not found"})
        doc = dict(row)
        try:
            doc['metadata'] = json.loads(doc['metadata'])
        except:
            pass
    return JSONResponse(content={"document": doc})

@app.post("/api/upload")
async def upload_document(file: UploadFile = File(...)):
    temp_path = f"/tmp/{uuid.uuid4()}.pdf"
    with open(temp_path, "wb") as f:
        f.write(await file.read())
        
    try:
        text = parse_pdf_native(temp_path)
        summary_extractive = summarize_text(text, sentences_count=4)
        summary = rewrite_summary_as_bullets(summary_extractive)
        
        # Spacy deep analysis
        metrics = extract_key_metrics(text)
        
        doc_id = str(uuid.uuid4())
        
        # Vectorize for RAG
        add_document_chunks(doc_id, text)
        
        status = "Safe"
        deadline_str = "-"
        
        parsed_dates = []
        for d in metrics['dates_found']:
            for fmt in ['%m/%d/%Y', '%m-%d-%Y', '%Y-%m-%d', '%d/%m/%Y']:
                try:
                    parsed_dates.append(datetime.strptime(d, fmt))
                    break
                except ValueError:
                    pass
                    
        if parsed_dates:
            earliest = min(parsed_dates)
            deadline_str = earliest.strftime('%Y-%m-%d')
            if earliest < datetime.now():
                status = "Overdue"
                
        with sqlite3.connect(DB_FILE) as conn:
            conn.execute(
                "INSERT INTO documents (id, filename, summary, status, deadline_str, metadata) VALUES (?, ?, ?, ?, ?, ?)",
                (doc_id, file.filename, summary, status, deadline_str, json.dumps(metrics))
            )
        return {"status": "success", "doc_id": doc_id}
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

@app.post("/api/chat")
async def chat_document(query: str = Form(...), doc_id: str = Form(...)):
    try:
        lower_q = query.lower()
        if "summary" in lower_q or "summarize" in lower_q or "about" in lower_q:
            with sqlite3.connect(DB_FILE) as conn:
                cur = conn.cursor()
                cur.execute("SELECT summary FROM documents WHERE id = ?", (doc_id,))
                row = cur.fetchone()
                if row and row[0]:
                    return {"answer": f"**Analyzed Summary:**\n\n{row[0]}"}
        
        answer = query_rag(query, doc_id)
        if "Generative engine failed" in answer:
            answer = "I'm still downloading my Generative AI core! Give me a few minutes!"
        return {"answer": answer}
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

# Serve Frontend Single Page Application
frontend_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
if os.path.exists(frontend_dir):
    app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")
