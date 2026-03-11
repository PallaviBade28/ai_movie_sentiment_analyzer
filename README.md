# AI Movie Sentiment Analysis Web Application

Full-stack AI product for classifying movie review sentiment as **Positive** or **Negative** using a RoBERTa transformer model.

## Project Structure

```text
sentiment-ai-project
│
├── model
│   └── sentiment_model
│       ├── config.json
│       ├── model.safetensors
│       ├── tokenizer.json
│       ├── merges.txt
│       └── vocab.json
│
├── backend
│   ├── api.py
│   └── requirements.txt
│
├── frontend
│   ├── index.html
│   ├── style.css
│   ├── app.js
│   └── assets
│       └── movie_images
│
├── utils
│   └── predictor.py
│
└── README.md
```

## Backend (FastAPI + RoBERTa)

### Install dependencies

```bash
pip install -r backend/requirements.txt
```

### Run API

```bash
python -m uvicorn backend.api:app --reload
```

API docs: http://127.0.0.1:8000/docs

## Frontend (Cinematic UI)

Open `frontend/index.html` directly, or serve the project root:

```bash
python -m http.server 5500
```

Then browse to: http://127.0.0.1:5500/frontend/index.html

## One-click Launcher (Windows)

Start backend + frontend together:

```bash
python run_app.py
```

Or double-click `start_app.bat`.

## End-to-end Flow

User enters review → Frontend sends request → FastAPI backend → RoBERTa model → Prediction returned → UI displays sentiment + confidence.

## Popular Movies Data Basis

The frontend genre chips load movie ranking from backend endpoint `/popular-movies`.

- If `TMDB_API_KEY` is set in your environment, data source is live TMDB popularity by genre.
- If `TMDB_API_KEY` is not set, backend uses local weighted ranking fallback and clearly labels the source.

Set API key on Windows PowerShell:

```powershell
$env:TMDB_API_KEY="your_tmdb_api_key_here"
python run_app.py
```

## Important Note

The model artifacts under `model/sentiment_model` are treated as source-of-truth and are not modified by this setup.
