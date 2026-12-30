def test_health_check_and_db_connectivity(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["database"] == "connected"


def test_swagger_docs_and_openapi_available(client):
    docs_resp = client.get("/docs")
    assert docs_resp.status_code == 200

    openapi_resp = client.get("/openapi.json")
    assert openapi_resp.status_code == 200
    paths = openapi_resp.json()["paths"]
    for expected in [
        "/api/auth/researcher/register",
        "/api/auth/researcher/login",
        "/api/auth/researcher/logout",
        "/api/documents/upload",
        "/api/documents",
        "/api/documents/{document_id}",
        "/api/chat",
        "/api/chat/sessions",
        "/api/chat/sessions/{session_id}/messages",
        "/api/student/quizzes/generate",
        "/api/student/quizzes/submit",
        "/api/research/compare",
        "/api/research/gaps",
    ]:
        assert expected in paths, f"Missing endpoint in OpenAPI schema: {expected}"
