# 🏛 ALIDA Enterprise V3
**Automated Legal Intelligence & Deadline Assistant**

ALIDA is a cutting-edge, fully autonomous agent deeply inspired by Google's NotebookLM. Built upon a highly-performant, decoupled modern web architecture, ALIDA natively reads, aggregates, and analyzes heavy legal documents autonomously entirely on your machine.

## ✨ Core NotebookLM Capabilities

- **Generative RAG Agent (`Qwen2.5`)**: By embedding an Instruction-Tuned Generative LLM natively utilizing HuggingFace Pipelines, ALIDA possesses true deductive intelligence. You can chat directly with your legal document within an encapsulated interface allowing intuitive, semantic, memory-bound question-answering.
- **Deep Data Dashboard (`Spacy` + `Chart.js`)**: ALIDA natively applies deep Named Entity Recognition processing traversing vast amounts of text almost instantaneously. By isolating and cross-referencing Organizations, Geographical Locations, and Key Individuals, it populates beautiful, dynamic interactive data arrays and pivot tables conditionally formatting to the unique complexity of any document.
- **Professional Insight Generation**: Utilizing algorithmic text-ranking routed heavily through the reasoning pipelines, your dense legal literature is automatically transformed into professional, highly impactful Markdown bulleted insights rendered flawlessly using Glassmorphic visual paradigms.

## 🚀 Cross-Platform Local Execution

ALIDA utilizes decoupled environment setups completely automating Python's heavy dependencies. 

### Native OS Operations (Zero Docker needed)
- **macOS / Linux:** Launch `./Start_ALIDA_Ultimate.command` (it securely encapsulates its own `.venv` context and manages local ports automatically).
- **Windows:** Double click or run `Start_ALIDA_Ultimate.bat`

### Containerized Environment & Deployment (Docker)
ALIDA runs natively via cloud-hosted containers or Docker Desktop. 
```bash
docker-compose up -d --build
```
Then navigate to `http://127.0.0.1:8000` to interact with the Master Dashboard!

## ⚡ Complete Technical Stack
- **Architecture Base**: `FastAPI`, `Uvicorn`, `SQLite3`
- **Analytics Subengine**: `PyMuPDF` (Native Parsing), `Spacy (en_core_web_sm)`, `Sumy`, `ChromaDB`
- **Agentic AI Core**: `HuggingFace Transformers`, `Qwen/Qwen2.5-0.5B-Instruct` (LLM), `PyTorch`
- **Frontend SPA**: Vanilla JavaScript, Custom Glassmorphism Design System, `Chart.js`, `marked.js`
- **Deployment Pipelines**: Pre-configured `.github/workflows` for automated network integrations, and deployment-ready `render.yaml` orchestration formats.
