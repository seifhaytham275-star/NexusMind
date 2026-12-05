# NexusMind

NexusMind is an independent AI workspace and developer API with two modes:

- Orbita Core: grounded answers from the public Orbita repository, with source-path citations and strict refusal when a fact is not established.
- CodeForge: software engineering, debugging, and data analysis.
- NexusMind API: first-party nxm_live_ developer keys and OpenAI-compatible endpoints.
- Self-hosted inference: an OpenAI-compatible model server that you operate. Gemini and OpenRouter are not required.

## Architecture

Web UI / developer SDK -> NexusMind FastAPI -> SQLite users, conversations, hashed API keys and usage.
Orbita Core retrieves from an allowlisted local copy of the Orbita GitHub repository.
CodeForge handles software engineering and data analysis.
Both modes call a separately hosted, self-hosted inference endpoint such as vLLM, llama.cpp, or Ollama.

The language model is not trained from scratch by this repository. NexusMind runs an open-weight model and grounds Orbita-specific answers with retrieval-augmented generation (RAG). Fine-tuning can be added later.

## Quick start

1. Install Python 3.11+ and copy .env.example to .env.
2. Set a strong APP_SECRET and configure MODEL_BASE_URL / MODEL_NAME.
3. Install dependencies: pip install -r requirements.txt.
4. Sync the Orbita source corpus: python scripts/sync_orbita.py --ref main.
5. Start NexusMind: uvicorn app.main:app --host 0.0.0.0 --port 8000.
6. Open http://127.0.0.1:8000, create an account, and open Settings to create a NexusMind API key.

## Self-hosted model

NexusMind sends requests to MODEL_BASE_URL using the OpenAI-compatible /chat/completions interface. Supported server families include vLLM, llama.cpp server, and Ollama's OpenAI-compatible API.

An optional GPU inference service is provided in docker-compose.inference.yml. It serves Qwen/Qwen3-8B with vLLM and requires Docker, NVIDIA Container Toolkit, and a suitable GPU:

    MODEL_API_KEY=local-dev-only docker compose -f docker-compose.inference.yml --profile gpu up

Model size, quantization, context length, and throughput depend on available GPU VRAM / system memory. A basic free web-app host is not sufficient to run an 8B model. The inference server is separate from the FastAPI app. MODEL_API_KEY is only a server-to-server credential for the model endpoint, not a NexusMind developer key.

For local development, run a smaller quantized model and point MODEL_BASE_URL to its local OpenAI-compatible endpoint.

## NexusMind developer API

Create and revoke keys in Settings -> Developer API Keys. A key is displayed only once; NexusMind stores only its SHA-256 digest.

- GET /v1/models
- POST /v1/chat/completions
- Model IDs: nexusmind-codeforge and nexusmind-orbita
- Authentication: Authorization: Bearer nxm_live_...
- Default limit: 60 requests per API key per minute (configurable).
- Streaming is not enabled in this initial API release.

Example:

    curl http://localhost:8000/v1/chat/completions \
      -H "Authorization: Bearer nxm_live_YOUR_KEY" \
      -H "Content-Type: application/json" \
      -d '{"model":"nexusmind-orbita","messages":[{"role":"user","content":"Explain Orbita plan entitlements and cite sources."}]}'

Never place a NexusMind key in browser JavaScript or commit it to Git. Revoke exposed keys immediately.

## Orbita verified knowledge

The initial corpus in knowledge_base/orbita/ is based on the public seifhaytham275-star/Orbita repository. Refresh it with:

    python scripts/sync_orbita.py --ref main

The sync script allowlists documentation, selected AI/API source files, package metadata, and SQL migrations. It excludes environment files, secrets, user records, and customer exports. The corpus is static repository knowledge, not a live connection to an Orbita tenant.

Live customer invoices, bookings, orders, payments, inventory, and subscription status are NOT accessible from this RAG corpus. A live connector must be implemented separately with Orbita authentication, organization membership checks, and tenant-scoped queries on every request. Until then NexusMind must say live data is unavailable rather than guess.

## Docker

    cp .env.example .env
    # Set APP_SECRET and MODEL_BASE_URL
    docker compose up --build

The web/API container does not bundle model weights or inference compute. Run the inference server separately and make it reachable from the NexusMind container.

## Security and deployment notes

- Use HTTPS in production and set a strong random APP_SECRET.
- Keep model server credentials in deployment secrets.
- API keys are shown once and stored hashed; users can revoke their own keys.
- SQLite is suitable for a private/small deployment. Use a managed database before public multi-tenant SaaS use.
- Add email verification, password reset, backups, monitoring, and persistent distributed rate-limit storage before public launch.
- CI runs compile checks and tests; passing CI does not prove the separately hosted model is online.
