"""Project 3: Railway Train Schedule — Indian Railway MCP Server."""

from __future__ import annotations

from datetime import datetime
import os
from typing import Any

import httpx
from dotenv import load_dotenv
from mcp.server.mcpserver import MCPServer

from railway_data import HYDERABAD_CLUSTER, TRAINS, find_train, resolve_station_code

load_dotenv()

mcp = MCPServer("indian-railway-mcp")


def validate_iso_date(date_str: str) -> str:
    """Validate YYYY-MM-DD travel date format."""
    cleaned = date_str.strip()
    datetime.strptime(cleaned, "%Y-%m-%d")
    return cleaned


def _station_matches(stop_code: str, target_code: str) -> bool:
    if stop_code == target_code:
        return True
    if target_code in HYDERABAD_CLUSTER and stop_code in HYDERABAD_CLUSTER:
        return True
    return False


async def _fetch_rapidapi(endpoint: str, params: dict[str, Any]) -> dict[str, Any] | None:
    """Query RapidAPI IRCTC endpoint when RAILWAY_API_KEY and RAILWAY_API_HOST are set."""
    api_key = os.getenv("RAILWAY_API_KEY", "").strip()
    api_host = os.getenv("RAILWAY_API_HOST", "").strip()
    if not api_key or not api_host:
        return None

    url = f"https://{api_host}/{endpoint.lstrip('/')}"
    headers = {
        "x-rapidapi-key": api_key,
        "x-rapidapi-host": api_host,
    }
    async with httpx.AsyncClient(timeout=20.0) as client:
        resp = await client.get(url, params=params, headers=headers)
        resp.raise_for_status()
        return resp.json()


@mcp.tool()
async def get_scheduled_trains(
    from_station: str,
    to_station: str,
    date: str,
) -> dict[str, Any]:
    """Get scheduled trains between two stations on a YYYY-MM-DD date."""
    src = resolve_station_code(from_station)
    dst = resolve_station_code(to_station)
    travel_date = validate_iso_date(date)

    live_data = await _fetch_rapidapi(
        "api/v3/trainBetweenStations",
        {"fromStationCode": src, "toStationCode": dst, "dateOfJourney": travel_date},
    )
    if live_data is not None:
        return {"source": "rapidapi", "from": src, "to": dst, "date": travel_date, "data": live_data}

    matches: list[dict[str, Any]] = []
    for train in TRAINS:
        route = train["route"]
        src_idx = next((i for i, s in enumerate(route) if _station_matches(s["station"], src)), None)
        dst_idx = next((i for i, s in enumerate(route) if _station_matches(s["station"], dst)), None)
        if src_idx is not None and dst_idx is not None and src_idx < dst_idx:
            matches.append(
                {
                    "train_number": train["train_number"],
                    "train_name": train["train_name"],
                    "from_station": route[src_idx]["station"],
                    "departure": route[src_idx]["departure"],
                    "to_station": route[dst_idx]["station"],
                    "arrival": route[dst_idx]["arrival"],
                    "classes": train["classes"],
                    "runs_on": train["runs_on"],
                }
            )

    return {
        "source": "sample_schedule_dataset",
        "from": src,
        "to": dst,
        "date": travel_date,
        "count": len(matches),
        "trains": matches,
    }


@mcp.tool()
async def get_train_info(train_query: str) -> dict[str, Any]:
    """Get detailed route and schedule for a train by name or number (e.g. 'KRISHNA EXP' or '17406')."""
    live_data = await _fetch_rapidapi("api/v1/searchTrain", {"query": train_query.strip()})
    if live_data is not None:
        return {"source": "rapidapi", "query": train_query, "data": live_data}

    train = find_train(train_query)
    if not train:
        raise ValueError(f"Train not found in dataset: {train_query!r}")
    return {"source": "sample_schedule_dataset", "train": train}


@mcp.tool()
async def get_seat_availability(
    train_query: str,
    from_station: str = "HYB",
    to_station: str = "TPTY",
    date: str = "2025-07-20",
    travel_class: str = "SL",
    quota: str = "GN",
) -> dict[str, Any]:
    """Check seat availability for a train between two stations on a given date."""
    src = resolve_station_code(from_station)
    dst = resolve_station_code(to_station)
    travel_date = validate_iso_date(date)
    cls = travel_class.strip().upper()
    qta = quota.strip().upper()

    train = find_train(train_query)
    train_no = train["train_number"] if train else train_query.strip()

    live_data = await _fetch_rapidapi(
        "api/v1/checkSeatAvailability",
        {
            "classType": cls,
            "fromStationCode": src,
            "quota": qta,
            "toStationCode": dst,
            "trainNo": train_no,
            "date": travel_date,
        },
    )
    if live_data is not None:
        return {"source": "rapidapi", "train_number": train_no, "data": live_data}

    if not train:
        raise ValueError(f"Train not found in dataset: {train_query!r}")
    if cls not in train["classes"]:
        raise ValueError(f"Class {cls!r} not available on {train['train_name']}; valid: {train['classes']}")

    return {
        "source": "sample_availability_dataset",
        "train_number": train["train_number"],
        "train_name": train["train_name"],
        "from": src,
        "to": dst,
        "date": travel_date,
        "class": cls,
        "quota": qta,
        "availability": [
            {"date": travel_date, "status": "AVAILABLE-0042", "confirm_probability": "98%"},
        ],
    }


@mcp.tool()
async def get_train_live_status(train_number: str, date: str) -> dict[str, Any]:
    """Get live running status (location, delay, next stop) for a train number and YYYY-MM-DD date."""
    travel_date = validate_iso_date(date)
    cleaned_no = train_number.strip().split()[0]

    live_data = await _fetch_rapidapi(
        "api/v1/liveTrainStatus",
        {"trainNo": cleaned_no, "startDay": "1"},
    )
    if live_data is not None:
        return {"source": "rapidapi", "train_number": cleaned_no, "date": travel_date, "data": live_data}

    train = find_train(cleaned_no)
    if not train:
        raise ValueError(f"Train number not found in dataset: {cleaned_no!r}")

    current_stop = train["route"][min(1, len(train["route"]) - 1)]
    next_stop = train["route"][min(2, len(train["route"]) - 1)]
    return {
        "source": "sample_live_status_dataset",
        "train_number": train["train_number"],
        "train_name": train["train_name"],
        "date": travel_date,
        "current_station": f"{current_stop['name']} ({current_stop['station']})",
        "delay_minutes": 12,
        "status_message": "Running 12 mins late",
        "next_station": f"{next_stop['name']} ({next_stop['station']})",
        "expected_arrival": next_stop["arrival"],
    }


if __name__ == "__main__":
    mcp.run()
