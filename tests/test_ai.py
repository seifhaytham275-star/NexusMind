import httpx
import pytest
from app.ai import generate, AIUnavailable
from app.config import get_settings

@pytest.mark.anyio
async def test_generate_calls_openai_compatible_local_endpoint(monkeypatch):
    cfg = get_settings()
    monkeypatch.setattr(cfg, "model_base_url", "http://model.test/v1")
    monkeypatch.setattr(cfg, "model_name", "test-model")
    monkeypatch.setattr(cfg, "model_api_key", "local-secret")
    monkeypatch.setattr(cfg, "model_temperature", 0.2)

    async def handler(request):
        assert request.url.path == "/v1/chat/completions"
        assert request.headers["authorization"] == "Bearer local-secret"
        return httpx.Response(200, json={"choices": [{"message": {"content": "ready"}}]})

    transport = httpx.MockTransport(handler)
    original = httpx.AsyncClient

    class MockClient(original):
        def __init__(self, *args, **kwargs):
            kwargs["transport"] = transport
            super().__init__(*args, **kwargs)

    monkeypatch.setattr(httpx, "AsyncClient", MockClient)
    assert await generate([{"role": "user", "content": "ping"}]) == "ready"
