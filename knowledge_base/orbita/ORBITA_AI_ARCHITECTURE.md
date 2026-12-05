# Orbita AI architecture — verified source notes

Sources:
- https://github.com/seifhaytham275-star/Orbita/blob/main/src/lib/ai/provider.ts
- https://github.com/seifhaytham275-star/Orbita/blob/main/src/lib/ai/credentials.ts
- https://github.com/seifhaytham275-star/Orbita/blob/main/src/lib/ai/user-openrouter-key.ts
- https://github.com/seifhaytham275-star/Orbita/blob/main/src/app/api/chat/route.ts
- https://github.com/seifhaytham275-star/Orbita/blob/main/src/app/api/astro/route.ts
- https://github.com/seifhaytham275-star/Orbita/blob/main/docs/ASTRO_ENTERPRISE_PHASE_1.md

The repository contains more than one AI-provider path. The shared provider module supports an OpenAI-compatible Vercel AI Gateway configuration through server-side environment variables. Astro's route contains a server-side OpenRouter response-generation function. Orbita Chat's route calls OpenRouter with a server-only platform key. The README describes Max and Business response generation as using an Orbita-managed OpenRouter key. Therefore do not claim that every Orbita AI feature uses one unified provider path.

The user-owned provider-key migration 0026 exists in the repository, but the current settings route returns HTTP 410 for customer-supplied keys and states that keys are centrally managed by Orbita. Treat this as an important historical/source conflict: migration presence alone does not mean the current UI accepts personal keys.

The Astro Enterprise Phase 1 design document says the model only classifies requests into specialist agents; deterministic server-side handlers execute operations. The model is not allowed to invoke tools, write to the database, or approve an action. Keyword routing is a fallback. Sensitive actions retain owner/manager approval requirements.

NexusMind is an independent knowledge and inference service. Its model must not be represented as a live Orbita operator. Repository RAG may answer documented product and engineering questions, but real account data requires a separately authenticated, tenant-scoped Orbita connector.
