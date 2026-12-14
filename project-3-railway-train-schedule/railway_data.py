"""Reference Indian Railways station codes and sample schedules for Project 3."""

from __future__ import annotations

STATION_ALIASES: dict[str, str] = {
    "hyderabad": "HYB",
    "hyb": "HYB",
    "secunderabad": "SC",
    "sc": "SC",
    "tirupati": "TPTY",
    "tpty": "TPTY",
    "vijayawada": "BZA",
    "bza": "BZA",
    "coimbatore": "CBE",
    "cbe": "CBE",
    "adilabad": "ADB",
    "adb": "ADB",
}

TRAINS: list[dict] = [
    {
        "train_number": "17406",
        "train_name": "KRISHNA EXP",
        "source": "ADB",
        "destination": "TPTY",
        "runs_on": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        "classes": ["SL", "3A", "2A", "CC"],
        "route": [
            {"station": "ADB", "name": "Adilabad", "arrival": "Start", "departure": "20:55", "day": 1},
            {"station": "SC", "name": "Secunderabad Jn", "arrival": "05:45", "departure": "06:00", "day": 2},
            {"station": "BZA", "name": "Vijayawada Jn", "arrival": "12:40", "departure": "12:55", "day": 2},
            {"station": "TPTY", "name": "Tirupati", "arrival": "21:15", "departure": "End", "day": 2},
        ],
    },
    {
        "train_number": "17230",
        "train_name": "SABARI EXPRESS",
        "source": "SC",
        "destination": "TVC",
        "runs_on": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        "classes": ["SL", "3A", "2A", "3E"],
        "route": [
            {"station": "SC", "name": "Secunderabad Jn", "arrival": "Start", "departure": "12:20", "day": 1},
            {"station": "BZA", "name": "Vijayawada Jn", "arrival": "17:45", "departure": "18:00", "day": 1},
            {"station": "TPTY", "name": "Tirupati", "arrival": "00:35", "departure": "00:40", "day": 2},
            {"station": "CBE", "name": "Coimbatore Jn", "arrival": "09:20", "departure": "09:25", "day": 2},
        ],
    },
    {
        "train_number": "12734",
        "train_name": "NARAYANADRI EXP",
        "source": "SC",
        "destination": "TPTY",
        "runs_on": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        "classes": ["SL", "3A", "2A", "1A"],
        "route": [
            {"station": "SC", "name": "Secunderabad Jn", "arrival": "Start", "departure": "18:25", "day": 1},
            {"station": "TPTY", "name": "Tirupati", "arrival": "06:05", "departure": "End", "day": 2},
        ],
    },
    {
        "train_number": "12797",
        "train_name": "VENKATADRI EXP",
        "source": "KCG",
        "destination": "CTO",
        "runs_on": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        "classes": ["SL", "3A", "2A", "1A"],
        "route": [
            {"station": "HYB", "name": "Hyderabad Deccan", "arrival": "Start", "departure": "20:05", "day": 1},
            {"station": "TPTY", "name": "Tirupati", "arrival": "07:20", "departure": "07:25", "day": 2},
        ],
    },
    {
        "train_number": "12794",
        "train_name": "RAYALASEEMA EXP",
        "source": "NZB",
        "destination": "TPTY",
        "runs_on": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        "classes": ["SL", "3A", "2A"],
        "route": [
            {"station": "SC", "name": "Secunderabad Jn", "arrival": "17:20", "departure": "17:30", "day": 1},
            {"station": "TPTY", "name": "Tirupati", "arrival": "06:45", "departure": "End", "day": 2},
        ],
    },
]

HYDERABAD_CLUSTER = {"HYB", "SC", "KCG"}


def resolve_station_code(station: str) -> str:
    """Resolve city or station name to Indian Railways station code."""
    cleaned = station.strip()
    if not cleaned:
        raise ValueError("Station name/code cannot be empty.")
    return STATION_ALIASES.get(cleaned.lower(), cleaned.upper())


def find_train(train_query: str) -> dict | None:
    """Find a train in the local dataset by train number or partial name."""
    query = train_query.strip().lower()
    if not query:
        raise ValueError("train_query cannot be empty.")
    for train in TRAINS:
        if train["train_number"] == query or query in train["train_name"].lower():
            return train
    return None
