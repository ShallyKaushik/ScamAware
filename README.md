# ScamAware — AI Scam Analysis & Multilingual Awareness Studio

**ScamAware** (by **EnfoldAI**) is a full-stack AI-powered scam detection and multilingual public-awareness platform. Users can submit suspicious messages, screenshots, or public scam advisories, automatically mask sensitive personal information (PII), analyze scam risk via Google Gemini, and generate ready-to-share **English** and **Hindi** awareness assets: **Instagram Carousels (PNG + ZIP)**, **Static Posters (PNG + A4 PDF)**, and **9:16 Vertical Reels (MP4 with local voiceover & captions)**.

---

## Screenshots

### ScamAware Dashboard (Live Analysis & Hindi Poster Preview)
![ScamAware Dashboard](docs/screenshots/dashboard-poster-hi.png)

### Sample Generated Visuals (`samples/fake_job_offer/`)
| English Carousel Slide | English Poster | Hindi Poster |
| :---: | :---: | :---: |
| ![English Carousel Slide](samples/fake_job_offer/carousel_en/slide_1.png) | ![English Poster](samples/fake_job_offer/poster_en/poster.png) | ![Hindi Poster](samples/fake_job_offer/poster_hi/poster.png) |

---

## Key Features

- **Multi-Modal Input Processing**:
  - **Text**: Suspicious SMS, WhatsApp forwards, email snippets, or job offers.
  - **Image Upload**: Screenshot OCR using **Tesseract OCR** and Pillow (`.png`, `.jpg`, `.jpeg`, `.webp`, `.bmp`, `.tiff`, up to `5 MB`).
  - **Public URL Extraction**: Static HTML article extraction via `httpx` + `BeautifulSoup` with SSRF protection (blocks `localhost`, private IPs, unsafe schemes, and executable/archive extensions; never opens or executes suspicious links in a browser).
- **Privacy Masking Before AI Processing**:
  - Automatically redacts email addresses (`[EMAIL]`), UPI IDs (`[UPI_ID]`), phone numbers (`[PHONE]`), and bank account numbers (`[ACCOUNT_NUMBER]`) before sending text to Gemini or returning processed output.
- **Gemini AI Scam Analysis + Automatic Fallback**:
  - Identifies **Scam Category**, **Risk Level** (`Low`, `Medium`, `High`), **Warning Signs**, **Plain-Language Explanation**, and **Recommended Safe Actions** using structured Pydantic schemas.
  - Gracefully falls back to a clearly labelled rule-based analyzer on missing/invalid API keys, rate limits (`429`), timeouts, or service errors.
- **Multilingual Awareness Content & Visual Rendering (English & Hindi)**:
  - **Carousel**: 5–8 concise slides (< 12 words each) rendered as `1080×1080` PNGs and bundled into `carousel_slides.zip`.
  - **Poster**: High-contrast `1080×1350` PNG and print-ready **A4 PDF**.
  - **Reel**: 15–45s vertical `9:16` (`1080×1920`) H.264/AAC MP4 video with 5–6 Pillow/FFmpeg animated scenes, synchronized captions, and local TTS voiceover (`Windows SAPI5` / `eSpeak-NG`).
  - Every output includes **EnfoldAI** branding and verified official Indian cyber-safety reporting resources (`1930`, `cybercrime.gov.in`, and `Chakshu on Sanchar Saathi`).

---

## Tech Stack & Architecture

- **Frontend**: React 19, Vite 6, Tailwind CSS v4, Lucide Icons
- **Backend**: Python 3.11, FastAPI, Pydantic v2, `google-genai`, Pillow, `pytesseract`, `httpx`, `beautifulsoup4`, `python-dotenv`
- **Local Media & OCR Tools**: Tesseract OCR, FFmpeg (`libx264` + `aac`), eSpeak-NG / Windows SAPI5, Chromium/Microsoft Edge headless (for Devanagari + A4 PDF layout)

```text
ScamAware/
├── backend/
│   ├── main.py                     # FastAPI app, CORS, .env loading, error handlers
│   ├── requirements.txt            # Pinned Python dependencies
│   ├── .env.example                # Environment variable template
│   ├── models/                     # Pydantic schemas (analyze, generate, render)
│   ├── routes/                     # API endpoints (/api/analyze, /api/generate, /api/render/*)
│   ├── services/
│   │   ├── analyze_service.py      # Multi-modal input + PII masking + Gemini orchestration
│   │   ├── gemini_service.py       # Shared Gemini structured JSON client & error classifier
│   │   ├── fallback_service.py     # Rule-based scam analysis fallback
│   │   ├── ocr_service.py          # Tesseract OCR image extraction
│   │   ├── url_service.py          # Safe static article extraction
│   │   ├── generate_service.py     # Format dispatch for content generation
│   │   ├── formats/                # Modular Carousel, Poster, and Reel text generators
│   │   └── renderers/              # Carousel PNG/ZIP, Poster PNG/PDF, Reel MP4 & TTS renderers
│   └── utils/                      # Privacy masking & input/file/URL validators
├── frontend/
│   ├── src/
│   │   ├── App.jsx                 # Dashboard state & two-stage generation flow
│   │   ├── services/api.js         # Backend API client
│   │   └── components/             # Navbar, InputPanel, AnalysisCard, ContentPreview
│   └── package.json
├── samples/                        # End-to-end sample outputs by scam category
│   ├── fake_job_offer/
│   ├── bank_kyc_phishing/
│   └── electricity_disconnection_scam/
├── docs/screenshots/               # UI screenshots
└── .gitignore
```

---

## Installation Instructions

### Prerequisites
- **Python 3.11+**
- **Node.js 18+** and **npm**
- **Tesseract OCR** (e.g., `winget install UB-Mannheim.TesseractOCR` on Windows)
- **FFmpeg** (e.g., `winget install Gyan.FFmpeg` on Windows)
- **eSpeak-NG** for local Hindi/English TTS (e.g., `winget install eSpeak-NG.eSpeak-NG` on Windows)
- **Microsoft Edge or Google Chrome** (used headless for Hindi Devanagari shaping and A4 PDF rendering)

### 1. Backend Setup
```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```
Edit `backend/.env` and set your key:
```env
GEMINI_API_KEY=your_actual_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

### 2. Frontend Setup
```powershell
cd frontend
npm install
```

---

## How to Run Locally

Start the **Backend** (Terminal 1, from `backend/`):
```powershell
.\venv\Scripts\Activate.ps1
uvicorn main:app --reload
```
Backend runs at `http://localhost:8000` (interactive docs at `http://localhost:8000/docs`).

Start the **Frontend** (Terminal 2, from `frontend/`):
```powershell
npm run dev
```
Frontend runs at `http://localhost:5173`.

---

## API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Health-check route (`{"status": "ok", ...}`) |
| `POST` | `/api/analyze` | Accepts `multipart/form-data` (`input_type`: `text` \| `image` \| `url`, plus `text`, `file`, or `url`), masks PII, and returns structured scam analysis |
| `POST` | `/api/generate` | Accepts `{ analysis, language ("en" \| "hi"), format ("carousel" \| "poster" \| "reel") }` and returns structured awareness copy |
| `POST` | `/api/render/carousel` | Renders 5–8 `1080×1080` PNG slides and `carousel_slides.zip` |
| `POST` | `/api/render/poster` | Renders `1080×1350` PNG and print-ready A4 PDF |
| `POST` | `/api/render/reel` | Renders `1080×1920` (9:16) MP4 video with synced local TTS voiceover and captions |
| `GET` | `/api/render/files/{job_id}/{filename}` | Serves inline previews or downloads (`?download=1`) for rendered PNG, ZIP, PDF, and MP4 files |

---

## Sample Outputs

Complete end-to-end sample packages (original fictional input, `analysis.json`, English & Hindi Carousels + ZIP, English & Hindi Posters + A4 PDFs, and English & Hindi 9:16 Reels) are saved under `samples/`:
- [`samples/fake_job_offer/`](samples/fake_job_offer/) — Advance-fee work-from-home job offer demanding UPI/bank transfer
- [`samples/bank_kyc_phishing/`](samples/bank_kyc_phishing/) — Urgent KYC suspension SMS with phishing link and OTP request
- [`samples/electricity_disconnection_scam/`](samples/electricity_disconnection_scam/) — Disconnection threat demanding immediate UPI payment

---

## Limitations & Fallback Behavior

- **Gemini Fallback**: If `GEMINI_API_KEY` is missing/invalid, rate-limited (`429`), timed out, or the Gemini service returns a transient `503`, `/api/analyze` and `/api/generate` automatically switch to rule-based analysis and bilingual EN/HI templates, clearly labelled via `analysis_source: "rule_based_fallback"` / `generation_source: "rule_based_fallback"` and `fallback_reason`.
- **Rule-Based Nuance**: When Gemini is unavailable, keyword-based fallback analysis may classify educational anti-scam articles as high risk if the article quotes many scam phrases.
- **Local TTS Voice Quality**: `eSpeak-NG` (used for Hindi and fallback English) prioritizes 100% offline/free local synthesis over neural voice naturalness; Windows SAPI5 is used for English when accessible.
- **Static URL Extraction**: URL fetching parses static HTML only and does not execute client-side JavaScript, so JavaScript-only pages may yield limited text.
- **Generated Files Storage**: Rendered artifacts are saved locally under `backend/generated/` (excluded from Git via `.gitignore`).
