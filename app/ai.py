import httpx
from app.config import get_settings

class AIUnavailable(RuntimeError):
    pass

async def generate(messages: list[dict[str, str]], *, max_tokens: int | None = None) -> str:
    """Call a self-hosted OpenAI-compatible inference server."""
    cfg = get_settings()
    if not cfg.model_base_url:
        raise AIUnavailable("The self-hosted model endpoint is not configured.")
    headers = {"Content-Type": "application/json"}
    if cfg.model_api_key:
        headers["Authorization"] = f"Bearer {cfg.model_api_key}"
    payload = {
        "model": cfg.model_name,
        "messages": messages,
        "temperature": cfg.model_temperature,
        "max_tokens": max_tokens or cfg.model_max_tokens,
    }
    try:
        async with httpx.AsyncClient(timeout=cfg.model_timeout_seconds) as client:
            response = await client.post(
                f"{cfg.model_base_url.rstrip('/')}/chat/completions",
                json=payload,
                headers=headers,
            )
            response.raise_for_status()
            data = response.json()
    except httpx.TimeoutException as exc:
        raise AIUnavailable("The self-hosted model timed out. Check the inference server and try again.") from exc
    except httpx.HTTPStatusError as exc:
        raise AIUnavailable(f"The self-hosted model returned HTTP {exc.response.status_code}.") from exc
    except httpx.HTTPError as exc:
        raise AIUnavailable("Cannot reach the self-hosted model. Start the inference server and verify MODEL_BASE_URL.") from exc
    try:
        content = data["choices"][0]["message"]["content"]
        if isinstance(content, list):
            content = "\n".join(part.get("text", "") for part in content if isinstance(part, dict))
        if not isinstance(content, str) or not content.strip():
            raise ValueError("empty model response")
        return content.strip()
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise AIUnavailable("The self-hosted model returned no usable text.") from exc
