"""Unit tests for Project 5: Learning Path Generator."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from learning_path_mcp_server import mcp, plan_learning_path
from utils import (
    build_learning_path_prompt,
    build_tools_config,
    extract_days_from_goal,
    generate_offline_learning_path,
)


def test_extract_days_from_goal() -> None:
    assert extract_days_from_goal("I want to learn Python basics in 5 days") == 5
    assert extract_days_from_goal("Learn SQL") == 5
    assert extract_days_from_goal("Bootcamp in 30 days") == 14


def test_build_tools_config_youtube_and_notion() -> None:
    cfg = build_tools_config(
        youtube_mcp_url="https://backend.composio.dev/v3/mcp/yt/mcp",
        notion_mcp_url="https://backend.composio.dev/v3/mcp/nt/mcp",
        composio_api_key="comp_123",
    )
    assert set(cfg.keys()) == {"youtube", "notion"}
    assert cfg["youtube"]["transport"] == "streamable_http"
    assert cfg["youtube"]["headers"]["x-api-key"] == "comp_123"


def test_build_tools_config_requires_youtube() -> None:
    with pytest.raises(ValueError, match="YouTube MCP URL"):
        build_tools_config("")


def test_build_learning_path_prompt_contains_goal() -> None:
    prompt = build_learning_path_prompt("Learn MCP in 3 days")
    assert "User Goal: Learn MCP in 3 days" in prompt
    assert "YouTube Link" in prompt


def test_generate_offline_learning_path() -> None:
    outline = generate_offline_learning_path("I want to learn Python basics in 4 days")
    assert outline["days"] == 4
    assert len(outline["plan"]) == 4
    assert outline["plan"][0]["day"] == 1


def test_plan_learning_path_tool() -> None:
    res = plan_learning_path("Learn FastAPI in 3 days")
    assert res["days"] == 3


def test_mcp_server_registers_all_tools() -> None:
    tools = asyncio.run(mcp.list_tools())
    names = {t.name for t in tools}
    assert names == {
        "plan_learning_path",
        "get_agent_prompt",
        "preview_mcp_client_config",
    }
