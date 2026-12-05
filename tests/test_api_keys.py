from fastapi.testclient import TestClient

def test_api_key_lifecycle_and_openai_models_endpoint():
    from app.main import app
    from app.database import connection, init_db
    init_db()
    client = TestClient(app)

    signup = client.post("/api/auth/register", json={
        "email": "developer@example.test",
        "password": "a-secure-test-password",
    })
    assert signup.status_code == 200

    created = client.post("/api/keys", json={"name": "CI integration"})
    assert created.status_code == 200
    payload = created.json()
    key = payload["key"]
    assert key.startswith("nxm_live_")
    assert "key_hash" not in payload

    with connection() as conn:
        row = conn.execute("SELECT key_hash FROM api_keys WHERE id=?", (payload["id"],)).fetchone()
        assert row["key_hash"] != key

    models = client.get("/v1/models", headers={"Authorization": f"Bearer {key}"})
    assert models.status_code == 200
    assert {item["id"] for item in models.json()["data"]} == {
        "nexusmind-codeforge", "nexusmind-orbita"
    }

    revoked = client.delete(f"/api/keys/{payload['id']}")
    assert revoked.status_code == 200
    rejected = client.get("/v1/models", headers={"Authorization": f"Bearer {key}"})
    assert rejected.status_code == 401
