# AERIX AI — All-in-One 3D Modeling, Coding & Bilingual Voice Teacher

**AERIX** is an all-in-one AI workspace built to bring **3D modeling**, **coding assistance**, and **natural voice chatting** together in a single place.

---

## Why AERIX Was Built

Most AI tools force you to jump between separate apps—one for coding, another for 3D prototyping, and another for voice. On top of that, **typing everything out can be slow and inconvenient**, especially when you are learning a new concept or multitasking.

AERIX solves this by giving users a **real teacher's experience** in both **Sinhala (සිංහල)** and **English**:
* Speak naturally instead of typing long prompts—and listen to clear, human-like explanations.
* Learn visually with **animated diagrams**, **comparison tables**, and **color-highlighted code**.
* Prototype **interactive 3D models** from plain text and inspect the generated Three.js code side by side.

---

## Key Features

### 1. Bilingual Voice Teacher (Sinhala & English)
* **Hands-Free Learning**: Talk directly to AERIX using your microphone with an interactive audio frequency visualizer.
* **Natural Voices per Language**:
  * **English**: Powered by **ElevenLabs** (`eleven_flash_v2_5`) for warm, expressive, teacher-like speech (with Microsoft Neural `edge-tts` and `gTTS` fallback).
  * **Sinhala (සිංහල)**: Powered by **Google Gemini TTS** (`gemini-3.8-flash-tts` → `gemini-3.8-flash-lite-tts` returning `audio/wav`) for natural spoken Sri Lankan Sinhala, with automatic fallback to **Microsoft Neural Voices** (`si-LK-ThiliniNeural` / `si-LK-SameeraNeural` via `edge-tts`) and `gTTS`.
* **Conversational Voice Mode & Clean Speech**:
  * Voice chats automatically enable `voice_mode` for concise, friendly 1–2 sentence responses.
  * Both the Voice modal and per-message **Listen** button route through `/voice/speak`, stripping bracketed text `(...)` / `[...]`, Mermaid diagrams, tables, and markdown clutter before synthesis.
* **Clean Voice Sessions**: Each time you open the Voice Assistant, it starts in a fresh, dedicated chat session so your voice conversations stay organized.

### 2. Coding & Visual Learning Assistant
* **Structured Teacher-Style Explanations**: Breaks down complex topics into clean paragraphs, bullet points, comparison tables (`remark-gfm`), and clear headings.
* **Syntax-Highlighted Code**: Renders code blocks in **JetBrains Mono** with **PrismJS** syntax coloring and one-click copy.
* **Animated Architecture Diagrams**: Automatically turns `mermaid` blocks into interactive dark-themed SVG flowcharts with animated connection lines.
* **Multi-Source Knowledge (RAG + Live Search)**: Grounds answers in local documentation (**FAISS** vector search with `all-MiniLM-L6-v2`), **DuckDuckGo** live web search, and **Wikipedia** using **Groq** LLMs with automatic model fallback.

### 3. In-Browser 3D Modeling Studio (Three.js / WebGL)
* **Text-to-3D Generation**: Describe any 3D object in plain English and generate procedural Three.js scenes via **Gemini (`gemini-3.5-flash-lite` / `gemini-3.8-flash`)** with automatic Groq fallback.
* **Side-by-Side Code View**: View and copy the live Three.js script right next to the interactive 3D viewport without blocking the model.
* **GLB Import & Export**: Drag and drop `.glb` / `.gltf` models directly onto the canvas (with automatic camera centering) or export generated scenes as `.glb` files.
* **Minimalist Workspace**: Clean matte-dark interface with borderless header actions, 3-point + hemisphere studio lighting rig, and elevated 3/4 camera auto-framing.

### 4. Resilient Topic-Based Chat Memory
* Stores multi-turn conversations in **MongoDB Atlas**, automatically naming each session by topic from your first prompt, with an automatic **in-memory fallback** if the database is unreachable.

---

## System Architecture

```mermaid
flowchart LR
    U[Browser / React 19 + Three.js] -->|POST /chat| API[FastAPI Backend :8000]
    U -->|GET /voice/speak| API
    U -->|POST /3d/generate| API
    API --> RAG[FAISS Vector Store]
    API --> Search[DuckDuckGo & Wikipedia]
    API --> LLM[Groq & Gemini APIs]
    API --> TTS[Gemini TTS, ElevenLabs & Edge-TTS]
    API --> DB[(MongoDB Atlas / Memory)]
```

---

## Repository Structure

```text
aerix-ai/
├── docker-compose.yml                  # Multi-container setup (Frontend + Backend)
├── backend/
│   ├── Dockerfile                      # Python 3.11-slim with CPU-only PyTorch
│   ├── app.py                          # FastAPI entrypoint & CORS middleware
│   ├── requirements.txt                # Python dependencies
│   ├── core/
│   │   └── config.py                   # Environment settings & model configs
│   ├── api/
│   │   ├── routes.py                   # REST endpoints (/chat, /voice/speak, /3d/generate, /sessions)
│   │   └── schemas.py                  # Pydantic request/response models
│   ├── services/
│   │   ├── llm_service.py              # Groq chat completion & English/Sinhala prompting
│   │   ├── rag_service.py              # Document chunking, embeddings & FAISS index
│   │   ├── search_service.py           # DuckDuckGo & Wikipedia lookup
│   │   ├── storage_service.py          # MongoDB Atlas + in-memory session storage
│   │   ├── voice_service.py            # ElevenLabs + Edge-TTS + Sinhala phonetics
│   │   └── three_generator_service.py  # Gemini/Groq Three.js procedural 3D generator
│   └── knowledge_base_pdfs/            # Indexed Markdown/PDF knowledge sources
└── frontend/
    ├── Dockerfile                      # Multi-stage Node 20 build -> Nginx Alpine
    ├── nginx.conf                      # Gzip, static asset caching & SPA fallback
    ├── package.json                    # React 19, Three.js, Mermaid, PrismJS
    └── src/
        ├── api/chatApi.js              # Axios API & speech URL helpers
        ├── components/ThreeCanvas/     # Three.js WebGL engine & GLB loader/exporter
        └── pages/
            ├── LandingPage/            # Hero, features & architecture overview
            ├── ChatPage/               # Sidebar, ChatPanel, MessageItem & VoiceAssistantModal
            └── ThreeStudio/            # Side-by-side 3D Studio workspace
```

---

## Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | React 19, React Router 7, Three.js, WebGL, Web Audio API, Mermaid.js, PrismJS, `react-markdown`, `remark-gfm`, Lucide Icons |
| **Backend** | Python 3.11, FastAPI, Uvicorn, Pydantic, `httpx`, `google-genai`, `groq` |
| **RAG & Search** | FAISS (`faiss-cpu`), Sentence Transformers (`all-MiniLM-L6-v2`), PyPDF, DuckDuckGo (`ddgs`), Wikipedia |
| **Voice & Audio** | Google Gemini TTS (`gemini-3.8-flash-tts` / `lite`), ElevenLabs (`eleven_flash_v2_5`), Microsoft Neural (`edge-tts`), `gTTS`, Web Speech API |
| **Database & DevOps** | MongoDB Atlas (`pymongo`), Docker, Docker Compose, Nginx Alpine |

---

## Quickstart

### 1. Configure Environment Variables
Create `backend/.env` with your API keys:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=qwen/qwen3.8-27b
GEMINI_API_KEY=your_gemini_api_key
ELEVENLABS_API_KEY=your_elevenlabs_api_key
ELEVENLABS_VOICE_ID=EXAVITQu4vr4xnSDxMaL
ELEVENLABS_MODEL_ID=eleven_flash_v2_5
MONGODB_URI=your_mongodb_atlas_uri
```

*(Optional for frontend builds targeting a remote backend: set `REACT_APP_API_BASE=https://your-backend-url`.)*

### 2. Run with Docker Compose *(Recommended)*

```powershell
docker compose up --build -d
```

* **Frontend**: `http://localhost:3000`
* **Backend API Docs**: `http://localhost:8000/docs`
* **Health Check**: `http://localhost:8000/health`

Stop containers anytime with `docker compose down`.

### Models & API Endpoints

| Task | Models / Engines | Endpoint |
| :--- | :--- | :--- |
| **Chat & Reasoning** | Groq (`qwen/qwen3.8-27b`, fallback `openai/gpt-oss-120b`, `20b`) | `POST /chat` |
| **RAG Embeddings** | `sentence-transformers/all-MiniLM-L6-v2` + FAISS | `POST /chat` |
| **3D Generation** | Gemini (`gemini-3.5-flash-lite`, `gemini-3.8-flash`) + Groq fallback | `POST /3d/generate` |
| **Sinhala Voice (TTS)** | Gemini TTS (`gemini-3.8-flash-tts` → `lite`) → `edge-tts` → `gTTS` | `GET / POST /voice/speak` |
| **English Voice (TTS)** | ElevenLabs (`eleven_flash_v2_5`) → `edge-tts` → `gTTS` | `GET / POST /voice/speak` |
| **Session Memory** | MongoDB Atlas with automatic in-memory fallback | `GET / DELETE /sessions`, `/history/{id}` |

> **Notes:**
> - **Gemini TTS Free Tier:** Free-tier keys allow 10 requests/day per TTS model (`gemini-3.8-flash-tts` and `gemini-3.8-flash-lite-tts`). Once exhausted, Sinhala speech automatically falls back to `edge-tts` (`si-LK-ThiliniNeural` / `SameeraNeural`).
> - **MongoDB Atlas:** Ensure your current IP is allowed in MongoDB Atlas Network Access; otherwise, the backend safely falls back to in-memory storage.

### 3. Run Locally (Without Docker)

**Backend:**
```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app:app --reload --port 8000
```

**Frontend:**
```powershell
cd frontend
npm install --legacy-peer-deps
npm start
```

---

## Author

**Ravindu Anjana** — Full-Stack & AI Systems Software Engineer  
GitHub: [ravinduanjana99](https://github.com/ravinduanjana99)
