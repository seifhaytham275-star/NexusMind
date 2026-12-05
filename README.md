# NexusMind

A dual-specialist AI workspace combining Orbita Core (verified operations and support) with CodeForge (software engineering and data analysis).

## Features

- FastAPI backend with SQLite accounts and conversation history.
- Responsive dark workspace UI with Orbita Core and CodeForge modes.
- OpenRouter-compatible and Google Gemini model providers.
- Server-side API key configuration; never expose provider keys to the browser.
- Orbita knowledge-base retrieval that refuses to invent policies or live account data.
- CSV, Excel, JSON, PDF, and source-file analysis.
- GitHub Actions CI for tests and Python compilation.

## Quick start

1. Use Python 3.11 or newer.
2. Copy `.env.example` to `.env` and configure a provider key.
3. Install dependencies: `pip install -r requirements.txt`.
4. Run: `uvicorn app.main:app --host 127.0.0.1 --port 8000`.
5. Open `http://127.0.0.1:8000`.

## Configuration

Set `AI_PROVIDER` to `openrouter` or `gemini`, then configure `OPENROUTER_API_KEY` or `GEMINI_API_KEY`. Configure `APP_SECRET` with a long random value before exposing the app beyond localhost. The application does not provide fake Orbita order, invoice, booking, or account records. Add verified Orbita source documents under `knowledge_base/`; live operations require a real backend adapter.

## Security

- Keep `.env` out of Git.
- Use HTTPS behind a trusted reverse proxy in production.
- Set a strong `APP_SECRET`.
- This starter uses a single SQLite database and signed HTTP-only session cookies; deploy behind a single trusted origin.
