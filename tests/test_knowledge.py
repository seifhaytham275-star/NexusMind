from app.knowledge import retrieve

def test_orbita_plan_knowledge_is_retrievable():
    results = retrieve("Orbita Business plan Chatbot Studio agent entitlements", limit=5)
    assert results
    assert any("ORBITA_PLAN_ENTITLEMENTS.md" in item["source"] for item in results)
    assert all(item["content"] for item in results)

def test_unknown_query_returns_no_matches():
    assert retrieve("zzzxqv completely unrelated token", limit=3) == []
