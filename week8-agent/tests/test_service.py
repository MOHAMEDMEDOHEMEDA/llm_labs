import asyncio
from unittest.mock import AsyncMock

from fastapi.testclient import TestClient

from week8_agent.service import app, resolve


def test_agent_checks_evidence_and_stops_repeated_calls():
    pick = {"source": "access#1", "quote": "15 minutes"}
    decide = AsyncMock(side_effect=[{"search": "password"}, pick])
    assert asyncio.run(resolve("reset?", decide)) == {"status": "answered", **pick}
    repeat = AsyncMock(return_value={"search": "password"})
    assert asyncio.run(resolve("reset?", repeat)) == {"status": "handoff"}
    assert repeat.await_count == 2
    assert asyncio.run(resolve("reset?", AsyncMock(return_value=pick))) == {"status": "handoff"}


def test_http_boundaries(monkeypatch):
    client = TestClient(app)
    assert client.get("/health").status_code == 200
    assert client.post("/answer", json={"question": " "}).status_code == 422
    monkeypatch.delenv("LAB_CHAT_MODEL", raising=False)
    assert client.post("/answer", json={"question": "refund?"}).status_code == 503
