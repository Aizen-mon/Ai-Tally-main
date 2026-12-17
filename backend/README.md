# Backend (Flask + SQLite)

## Setup

```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
```

## Configure

Copy `.env.example` to `.env` and add your Gemini API key. `.env` is ignored by
git, so never commit it. Without a key, the assistant falls back to a simple
rule-based parser and bill scanning is disabled.

Optional settings: `GEMINI_MODEL` (default `gemini-flash-latest`), `DATA_DIR`
(where `app.db` and uploads live).

## Run

```bash
python app.py
```

The API listens on http://127.0.0.1:5000/api

To point the frontend at this API, set:

```bash
VITE_API_BASE_URL=http://127.0.0.1:5000/api
```
