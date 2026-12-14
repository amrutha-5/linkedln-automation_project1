"""Unit tests for Project 1: LinkedIn Post Creation with Image."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from linkedin_mcp_server import (
    build_ugc_post_payload,
    generate_post_prompt,
    list_post_templates,
    mcp,
    publish_linkedin_post,
    validate_image_url,
)
from templates import DEFAULT_IMAGE_URL, get_template_text


def test_list_post_templates_returns_ten_items() -> None:
    templates = list_post_templates()
    assert len(templates) == 10
    assert templates[0]["id"] == "1"
    assert "#mcpmegaworkshop" in templates[0]["hashtags"]


def test_get_template_text_invalid_raises() -> None:
    with pytest.raises(ValueError, match="Unknown template_id"):
        get_template_text("999")


def test_validate_image_url_rejects_invalid() -> None:
    with pytest.raises(ValueError, match="Invalid image URL"):
        validate_image_url("ftp://example.com/image.png")
    assert validate_image_url(DEFAULT_IMAGE_URL) == DEFAULT_IMAGE_URL


def test_build_ugc_post_payload_structure() -> None:
    payload = build_ugc_post_payload(
        text="Hello MCP World!",
        image_url=DEFAULT_IMAGE_URL,
        author_urn="urn:li:person:12345",
        visibility="PUBLIC",
    )
    assert payload["author"] == "urn:li:person:12345"
    share = payload["specificContent"]["com.linkedin.ugc.ShareContent"]
    assert share["shareCommentary"]["text"] == "Hello MCP World!"
    assert share["media"][0]["originalUrl"] == DEFAULT_IMAGE_URL


def test_generate_post_prompt_contains_text_and_image() -> None:
    result = generate_post_prompt(template_id="2")
    assert "From learning AI to building with it" in result["post_text"]
    assert DEFAULT_IMAGE_URL in result["cursor_prompt"]


def test_publish_linkedin_post_dry_run_without_token(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("LINKEDIN_ACCESS_TOKEN", raising=False)
    res = asyncio.run(publish_linkedin_post(text="Test post", dry_run=True))
    assert res["status"] == "dry_run"
    assert res["payload"]["lifecycleState"] == "PUBLISHED"


def test_publish_linkedin_post_live_mocked(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LINKEDIN_ACCESS_TOKEN", "fake-token")
    monkeypatch.setenv("LINKEDIN_AUTHOR_URN", "urn:li:person:abc")

    mock_response = MagicMock()
    mock_response.headers = {"x-restli-id": "urn:li:share:987654"}
    mock_response.content = b'{"id": "urn:li:share:987654"}'
    mock_response.json.return_value = {"id": "urn:li:share:987654"}
    mock_response.raise_for_status.return_value = None

    mock_client = AsyncMock()
    mock_client.post.return_value = mock_response
    mock_client.__aenter__.return_value = mock_client
    mock_client.__aexit__.return_value = None

    with patch("linkedin_mcp_server.httpx.AsyncClient", return_value=mock_client):
        res = asyncio.run(publish_linkedin_post(text="Live mocked post", dry_run=False))

    assert res["status"] == "published"
    assert res["post_id"] == "urn:li:share:987654"
    mock_client.post.assert_awaited_once()


def test_mcp_server_registers_all_tools() -> None:
    tools = asyncio.run(mcp.list_tools())
    names = {t.name for t in tools}
    assert names == {
        "list_post_templates",
        "generate_post_prompt",
        "publish_linkedin_post",
        "upload_image_to_cloudinary",
    }
