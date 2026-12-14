"""Unit tests for Project 3: Railway Train Schedule MCP Server."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from railway_data import resolve_station_code
from railway_mcp_server import (
    get_scheduled_trains,
    get_seat_availability,
    get_train_info,
    get_train_live_status,
    mcp,
    validate_iso_date,
)


def test_resolve_station_code_aliases() -> None:
    assert resolve_station_code("Hyderabad") == "HYB"
    assert resolve_station_code("Tirupati") == "TPTY"
    assert resolve_station_code("sc") == "SC"


def test_validate_iso_date_rejects_bad_format() -> None:
    with pytest.raises(ValueError):
        validate_iso_date("20-07-2025")
    assert validate_iso_date("2025-07-20") == "2025-07-20"


def test_get_scheduled_trains_hyderabad_to_tirupati(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("RAILWAY_API_KEY", raising=False)
    res = asyncio.run(get_scheduled_trains("Hyderabad", "Tirupati", "2025-07-20"))
    assert res["from"] == "HYB"
    assert res["to"] == "TPTY"
    assert res["count"] >= 4
    names = {t["train_name"] for t in res["trains"]}
    assert "KRISHNA EXP" in names
    assert "SABARI EXPRESS" in names


def test_get_train_info_krishna_exp(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("RAILWAY_API_KEY", raising=False)
    res = asyncio.run(get_train_info("KRISHNA EXP"))
    assert res["train"]["train_number"] == "17406"
    assert len(res["train"]["route"]) >= 3


def test_get_seat_availability_valid_and_invalid_class(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("RAILWAY_API_KEY", raising=False)
    res = asyncio.run(
        get_seat_availability("KRISHNA EXP", "Hyderabad", "Tirupati", "2025-07-20", "SL")
    )
    assert res["availability"][0]["status"].startswith("AVAILABLE")

    with pytest.raises(ValueError, match="not available"):
        asyncio.run(
            get_seat_availability("KRISHNA EXP", "Hyderabad", "Tirupati", "2025-07-20", "1A")
        )


def test_get_train_live_status_sabari(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("RAILWAY_API_KEY", raising=False)
    res = asyncio.run(get_train_live_status("17230", "2025-07-17"))
    assert res["train_name"] == "SABARI EXPRESS"
    assert res["delay_minutes"] == 12


def test_rapidapi_path_used_when_configured(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("RAILWAY_API_KEY", "fake-rapid-key")
    monkeypatch.setenv("RAILWAY_API_HOST", "irctc1.p.rapidapi.com")

    mock_resp = MagicMock()
    mock_resp.json.return_value = {"status": True, "data": [{"train_number": "17406"}]}
    mock_resp.raise_for_status.return_value = None

    mock_client = AsyncMock()
    mock_client.get.return_value = mock_resp
    mock_client.__aenter__.return_value = mock_client
    mock_client.__aexit__.return_value = None

    with patch("railway_mcp_server.httpx.AsyncClient", return_value=mock_client):
        res = asyncio.run(get_scheduled_trains("HYB", "TPTY", "2025-07-20"))

    assert res["source"] == "rapidapi"
    assert res["data"]["status"] is True


def test_mcp_server_registers_all_tools() -> None:
    tools = asyncio.run(mcp.list_tools())
    names = {t.name for t in tools}
    assert names == {
        "get_scheduled_trains",
        "get_train_info",
        "get_seat_availability",
        "get_train_live_status",
    }
