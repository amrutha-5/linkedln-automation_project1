"""Unit tests for Project 2: Gmail + LinkedIn Cover Letter Automation."""

from __future__ import annotations

import asyncio
import base64
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gmail_linkedin_mcp_server import (
    apply_with_cover_letter,
    encode_gmail_raw_message,
    generate_cover_letter,
    get_linkedin_profile,
    mcp,
    send_gmail_message,
    validate_email,
)


def test_validate_email_rejects_bad_address() -> None:
    with pytest.raises(ValueError, match="Invalid email"):
        validate_email("not-an-email")
    assert validate_email("user@example.com") == "user@example.com"


def test_encode_gmail_raw_message_roundtrip() -> None:
    raw = encode_gmail_raw_message("hr@google.com", "Application", "Hello team")
    decoded = base64.urlsafe_b64decode(raw.encode("ascii")).decode("utf-8")
    assert "To: hr@google.com" in decoded
    assert "Subject: Application" in decoded
    assert "Hello team" in decoded


def test_generate_cover_letter_includes_company_and_skills() -> None:
    profile = {
        "name": "Amrutha",
        "headline": "AI Engineer",
        "skills": ["Python", "MCP"],
        "experience_summary": "Built 5 MCP projects.",
    }
    draft = generate_cover_letter("Google", "Software Engineer", profile=profile)
    assert "Google" in draft["subject"]
    assert "Amrutha" in draft["cover_letter"]
    assert "Python, MCP" in draft["cover_letter"]


def test_get_linkedin_profile_local_fallback(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("LINKEDIN_ACCESS_TOKEN", raising=False)
    profile = asyncio.run(get_linkedin_profile())
    assert profile["source"] == "local_profile_json"
    assert profile["name"]


def test_apply_with_cover_letter_dry_run(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("GMAIL_ACCESS_TOKEN", raising=False)
    monkeypatch.delenv("GMAIL_APP_PASSWORD", raising=False)
    res = asyncio.run(
        apply_with_cover_letter("Google", "example@gmail.com", dry_run=True)
    )
    assert res["delivery"]["status"] == "dry_run"
    assert "Google" in res["draft"]["cover_letter"]


def test_send_gmail_message_via_api_mocked(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GMAIL_ACCESS_TOKEN", "fake-gmail-token")
    mock_resp = MagicMock()
    mock_resp.json.return_value = {"id": "msg-123"}
    mock_resp.raise_for_status.return_value = None

    mock_client = AsyncMock()
    mock_client.post.return_value = mock_resp
    mock_client.__aenter__.return_value = mock_client
    mock_client.__aexit__.return_value = None

    with patch("gmail_linkedin_mcp_server.httpx.AsyncClient", return_value=mock_client):
        res = asyncio.run(
            send_gmail_message("example@gmail.com", "Cover Letter", "Hello!", dry_run=False)
        )

    assert res["status"] == "sent_via_gmail_api"
    assert res["id"] == "msg-123"


def test_mcp_server_registers_all_tools() -> None:
    tools = asyncio.run(mcp.list_tools())
    names = {t.name for t in tools}
    assert names == {
        "get_linkedin_profile",
        "generate_cover_letter",
        "send_gmail_message",
        "apply_with_cover_letter",
    }
