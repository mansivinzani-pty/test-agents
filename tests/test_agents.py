from unittest.mock import patch

import pytest
from pydantic_ai.models.test import TestModel

from support_agents import db
from support_agents.agents import AGENTS
from support_agents.llm import make_model


def test_database_is_seeded(monkeypatch, tmp_path):
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "shop.db"))
    assert db.get_customer("C-1")["email"] == "alice@example.com"
    assert [o["id"] for o in db.list_orders("C-1")] == ["A100", "A103"]


def test_all_agents_run_with_test_model(monkeypatch, tmp_path):
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "shop.db"))
    assert len(AGENTS) == 4
    for agent in AGENTS.values():
        with agent.override(model=TestModel()):
            assert agent.run_sync("hello A100").output


def test_without_identity_uses_gemini(monkeypatch):
    monkeypatch.delenv("AGENT_IDENTITY_ORDER", raising=False)
    assert make_model("order").startswith("google:")


def test_with_identity_routes_llm_through_gateway(monkeypatch, tmp_path):
    pytest.importorskip("pty_agent_sdk")
    monkeypatch.setenv("AGENT_IDENTITY_ORDER", str(tmp_path / "identity.json"))
    runtime = type("R", (), {"anthropic_kwargs": lambda self: {
        "base_url": "https://gateway.example", "api_key": "x", "default_headers": {}}})()
    with patch("pty_agent_sdk.AgentRuntime.load", return_value=runtime):
        model = make_model("order")
    assert str(model.client.base_url).startswith("https://gateway.example")
