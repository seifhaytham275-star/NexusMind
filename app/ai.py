import httpx
from app.config import get_settings

class AIUnavailable(RuntimeError):
    pass

async def generate(messages: list[dict[str, str]]) -> str:
    cfg = get_settings()
    if cfg.ai_provider == "gemini":
        if not cfg.gemini_api_key:
            raise AIUnavailable("Gemini is not configured. Add GEMINI_API_KEY to your server environment.")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{cfg.gemini_model}:generateContent?key={cfg.gemini_api_key}"
        system = "\n\n".join(m["content"] for m in messages if m["role"] == "system")
        contents = [{"role": "model" if m["role"] == "assistant" else "user", "parts": [{"text": m["content"]}]} for m in messages if m["role"] != "system"]
        payload = {"contents": contents, "systemInstruction": {"parts": [{"text": system}]}}
        async with httpx.AsyncClient(timeout=75) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            data = response.json()
        try:
            return data["candidates"][0]["content"]["parts"][0]["text"]
        except (KeyError, IndexError, TypeError):
            raise AIUnavailable("The Gemini provider returned no usable text.")
    if cfg.ai_provider != "openrouter":
        raise AIUnavailable("Unsupported AI_PROVIDER. Choose 'openrouter' or 'gemini'.")
    if not cfg.openrouter_api_key:
        raise AIUnavailable("OpenRouter is not configured. Add OPENROUTER_API_KEY to your server environment.")
    payload = {"model": cfg.openrouter_model, "messages": messages, "temperature": 0.3}
    headers = {"Authorization": f"Bearer {cfg.openrouter_api_key}", "Content-Type": "application/json", "HTTP-Referer": "http://localhost:8000", "X-Title": "NexusMind"}
    async with httpx.AsyncClient(timeout=75) as client:
        response = await client.post("https://openrouter.ai/api/v1/chat/completions", json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()
    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        raise AIUnavailable("The AI provider returned no usable text.")
