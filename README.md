# AI Tally

An AI bookkeeping assistant for small Indian businesses. You can create GST invoices, track
customers, payments and stock, scan paper bills, and talk to your books in plain English.
Everything is queued for sync to Tally Prime.

- **Frontend:** TanStack Start + React, Tailwind, shadcn/ui (`src/`)
- **Backend:** Flask + SQLite (`backend/`)
- **AI:** Google Gemini for bill scanning and natural-language commands. The app still runs
  without a key, using a built-in rule-based parser.

## Quick start

You need [Node.js 20+](https://nodejs.org) and [Python 3.10+](https://www.python.org/downloads/).

```bash
npm install
npm run setup   # creates backend/.venv, installs Python packages, creates backend/.env
npm run demo    # starts the backend and the web app together
```

Open the web app URL printed in the `[web]` line (usually http://localhost:8080).
The API runs on http://127.0.0.1:5000/api.

To turn on AI features, put a Gemini key in `backend/.env`. You can get a free one at
https://aistudio.google.com/apikey.

```
GEMINI_API_KEY=your-key-here
```

The assistant page shows **AI online** with a key and **Basic mode** without one.

## Useful commands

| Command | What it does |
| --- | --- |
| `npm run setup` | One-time backend setup (safe to re-run) |
| `npm run demo` | Start backend + web app. Ctrl+C stops both |
| `npm run demo:reset` | Delete the local database so fresh demo data loads on next start |
| `npm run lint` / `npm run build` | Lint / production build of the web app |

## Configuration

`backend/.env` (never commit this file):

| Variable | Default | Purpose |
| --- | --- | --- |
| `GEMINI_API_KEY` | empty | Enables AI parsing and bill scanning |
| `GEMINI_MODEL` | `gemini-flash-latest` | Gemini model to use |
| `TALLY_ENDPOINT` | empty | Tally Prime XML endpoint, e.g. `http://localhost:9000` |
| `OFFLINE_ONLY` | `true` | When true, syncing marks items done without contacting Tally |
| `DATA_DIR` | `backend/data` | Where `app.db` and uploads are stored |

The web app reads `VITE_API_BASE_URL` (default `http://127.0.0.1:5000/api`).

## Demo walkthrough

See [DEMO.md](DEMO.md) for a 5-minute script.
