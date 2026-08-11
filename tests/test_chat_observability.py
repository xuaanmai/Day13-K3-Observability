from __future__ import annotations

import json
import re
from pathlib import Path

from fastapi.testclient import TestClient

from app import logging_config
from app.main import app


def test_chat_response_log_exposes_quality_for_dashboard(
    monkeypatch, tmp_path: Path
) -> None:
    log_path = tmp_path / "logs.jsonl"
    monkeypatch.setattr(logging_config, "LOG_PATH", log_path)

    with TestClient(app) as client:
        response = client.post(
            "/chat",
            json={
                "user_id": "student-01",
                "session_id": "session-01",
                "feature": "qa",
                "message": "Explain observability",
            },
        )

    assert response.status_code == 200
    events = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()]
    request_event = next(event for event in events if event["event"] == "request_received")
    response_event = next(event for event in events if event["event"] == "response_sent")
    assert request_event["user_id_hash"] == "2a2006df8771"
    assert request_event["session_id"] == "session-01"
    assert request_event["feature"] == "qa"
    assert request_event["model"] == "claude-sonnet-4-5"
    assert request_event["env"] == "dev"
    assert response_event["quality_score"] == response.json()["quality_score"]
    assert response_event["session_id"] == "session-01"
    assert response_event["feature"] == "qa"
    assert response_event["model"] == "claude-sonnet-4-5"
    assert response_event["env"] == "dev"


def test_middleware_uses_incoming_x_request_id(monkeypatch, tmp_path: Path) -> None:
    """Request với x-request-id có sẵn phải được giữ nguyên."""
    log_path = tmp_path / "logs.jsonl"
    monkeypatch.setattr(logging_config, "LOG_PATH", log_path)

    with TestClient(app) as client:
        response = client.post(
            "/chat",
            headers={"x-request-id": "my-custom-id-123"},
            json={
                "user_id": "u1",
                "session_id": "s1",
                "feature": "qa",
                "message": "hello",
            },
        )

    assert response.status_code == 200
    assert response.headers["x-request-id"] == "my-custom-id-123"
    assert response.json()["correlation_id"] == "my-custom-id-123"


def test_middleware_generates_request_id_when_absent(monkeypatch, tmp_path: Path) -> None:
    """Request không có x-request-id phải sinh ID theo định dạng req-<8hex>."""
    log_path = tmp_path / "logs.jsonl"
    monkeypatch.setattr(logging_config, "LOG_PATH", log_path)

    with TestClient(app) as client:
        response = client.post(
            "/chat",
            json={
                "user_id": "u2",
                "session_id": "s2",
                "feature": "qa",
                "message": "hello",
            },
        )

    assert response.status_code == 200
    request_id = response.headers["x-request-id"]
    assert re.fullmatch(r"req-[0-9a-f]{8}", request_id), (
        f"Expected req-<8hex>, got: {request_id!r}"
    )
    assert response.json()["correlation_id"] == request_id


def test_middleware_no_context_leakage_between_requests(monkeypatch, tmp_path: Path) -> None:
    """Hai request liên tiếp không được rò context của nhau."""
    log_path = tmp_path / "logs.jsonl"
    monkeypatch.setattr(logging_config, "LOG_PATH", log_path)

    with TestClient(app) as client:
        r1 = client.post(
            "/chat",
            headers={"x-request-id": "first-request"},
            json={"user_id": "u1", "session_id": "s1", "feature": "qa", "message": "hello"},
        )
        r2 = client.post(
            "/chat",
            headers={"x-request-id": "second-request"},
            json={"user_id": "u2", "session_id": "s2", "feature": "qa", "message": "world"},
        )

    assert r1.headers["x-request-id"] == "first-request"
    assert r2.headers["x-request-id"] == "second-request"
    assert r1.json()["correlation_id"] == "first-request"
    assert r2.json()["correlation_id"] == "second-request"
    # The two correlation IDs must be different (no leakage)
    assert r1.headers["x-request-id"] != r2.headers["x-request-id"]


def test_middleware_response_headers_present(monkeypatch, tmp_path: Path) -> None:
    """Response phải có x-request-id và x-response-time-ms."""
    log_path = tmp_path / "logs.jsonl"
    monkeypatch.setattr(logging_config, "LOG_PATH", log_path)

    with TestClient(app) as client:
        response = client.post(
            "/chat",
            json={"user_id": "u3", "session_id": "s3", "feature": "qa", "message": "test"},
        )

    assert response.status_code == 200
    assert "x-request-id" in response.headers
    assert "x-response-time-ms" in response.headers
    # response time must be a valid non-negative number
    elapsed = float(response.headers["x-response-time-ms"])
    assert elapsed >= 0
