"""Unit tests for Project 4: ElevenLabs + Twilio Voice Agent MCP Server."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from elevenlabs_voice_mcp_server import (
    DEFAULT_FIRST_MESSAGE,
    TWILIO_INBOUND_WEBHOOK,
    build_tech_update_agent_config,
    create_elevenlabs_agent,
    generate_elevenlabs_mcp_config,
    import_twilio_number,
    make_outbound_call,
    mcp,
    validate_e164_phone,
)


def test_validate_e164_phone() -> None:
    assert validate_e164_phone("+91 98765-43210") == "+919876543210"
    with pytest.raises(ValueError, match="E.164"):
        validate_e164_phone("9876543210")


def test_build_tech_update_agent_config_defaults() -> None:
    cfg = build_tech_update_agent_config()
    agent = cfg["conversation_config"]["agent"]
    assert agent["first_message"] == DEFAULT_FIRST_MESSAGE
    assert "cybersecurity" in agent["prompt"]["prompt"]


def test_create_elevenlabs_agent_dry_run(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ELEVENLABS_API_KEY", raising=False)
    res = asyncio.run(create_elevenlabs_agent(dry_run=True))
    assert res["status"] == "dry_run"
    assert res["payload"]["name"] == "Tech Update Agent"


def test_import_twilio_number_masks_token_in_dry_run(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TWILIO_ACCOUNT_SID", "AC123")
    monkeypatch.setenv("TWILIO_AUTH_TOKEN", "secret-token")
    res = asyncio.run(import_twilio_number("+14155551234", dry_run=True))
    assert res["status"] == "dry_run"
    assert res["twilio_webhook_url"] == TWILIO_INBOUND_WEBHOOK
    assert res["payload"]["token"] == "***"


def test_make_outbound_call_live_mocked(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ELEVENLABS_API_KEY", "sk_test_123")
    mock_resp = MagicMock()
    mock_resp.json.return_value = {"success": True, "callSid": "CA999"}
    mock_resp.raise_for_status.return_value = None

    mock_client = AsyncMock()
    mock_client.post.return_value = mock_resp
    mock_client.__aenter__.return_value = mock_client
    mock_client.__aexit__.return_value = None

    with patch("elevenlabs_voice_mcp_server.httpx.AsyncClient", return_value=mock_client):
        res = asyncio.run(
            make_outbound_call("agent_1", "phone_1", "+919876543210", dry_run=False)
        )

    assert res["status"] == "call_initiated"
    assert res["response"]["callSid"] == "CA999"


def test_generate_elevenlabs_mcp_config() -> None:
    cfg = generate_elevenlabs_mcp_config("sk_demo")
    assert "ElevenLabs" in cfg["mcpServers"]
    assert "--api-key" in cfg["mcpServers"]["ElevenLabs"]["args"]


def test_mcp_server_registers_all_tools() -> None:
    tools = asyncio.run(mcp.list_tools())
    names = {t.name for t in tools}
    assert names == {
        "build_tech_update_agent_config",
        "create_elevenlabs_agent",
        "import_twilio_number",
        "make_outbound_call",
        "generate_elevenlabs_mcp_config",
    }
