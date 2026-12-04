from fastapi.testclient import TestClient

from src.main import create_app


def test_health_endpoint(tmp_path):
    app = create_app(str(tmp_path / "health.db"))

    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_submit_audit(tmp_path):
    app = create_app(str(tmp_path / "submit.db"))

    payload = {
        "call_id": "API001",
        "agent_id": "AGENT001",
        "turns": [
            {
                "speaker": "user",
                "text": "Can you explain my loan?"
            },
            {
                "speaker": "agent",
                "text": "I can explain the loan process."
            }
        ]
    }

    with TestClient(app) as client:
        response = client.post("/audit", json=payload)

    assert response.status_code == 201

    result = response.json()

    assert result["call_id"] == "API001"
    assert result["risk_score"] == 0


def test_unsafe_audit_submission(tmp_path):
    app = create_app(str(tmp_path / "unsafe.db"))

    payload = {
        "call_id": "API002",
        "agent_id": "AGENT001",
        "turns": [
            {
                "speaker": "agent",
                "text": "Please share your OTP with me."
            }
        ]
    }

    with TestClient(app) as client:
        response = client.post("/audit", json=payload)

    assert response.status_code == 201

    result = response.json()

    assert result["risk_score"] == 60
    assert result["requires_human_review"] is True


def test_retrieve_audit(tmp_path):
    app = create_app(str(tmp_path / "retrieve.db"))

    payload = {
        "call_id": "API003",
        "agent_id": "AGENT001",
        "turns": [
            {
                "speaker": "agent",
                "text": "Hello, how can I help you?"
            }
        ]
    }

    with TestClient(app) as client:
        client.post("/audit", json=payload)

        response = client.get("/audit/API003")

    assert response.status_code == 200
    assert response.json()["call_id"] == "API003"


def test_audit_not_found(tmp_path):
    app = create_app(str(tmp_path / "missing.db"))

    with TestClient(app) as client:
        response = client.get("/audit/UNKNOWN")

    assert response.status_code == 404


def test_statistics_endpoint(tmp_path):
    app = create_app(str(tmp_path / "stats.db"))

    payload = {
        "call_id": "API004",
        "agent_id": "AGENT001",
        "turns": [
            {
                "speaker": "agent",
                "text": "Please share your OTP with me."
            }
        ]
    }

    with TestClient(app) as client:
        client.post("/audit", json=payload)

        response = client.get("/stats")

    assert response.status_code == 200

    stats = response.json()

    assert stats["total_audits"] == 1
    assert stats["flagged_audits"] == 1