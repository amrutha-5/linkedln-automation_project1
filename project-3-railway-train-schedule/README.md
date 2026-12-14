# Project 3 — Railway Train Schedule (Indian Railway MCP)

MCP server, CLI, and Cursor configuration for querying Indian Railways schedules, train routes, seat availability, and live running status.

## MCP Tools (`railway_mcp_server.py`)
- `get_scheduled_trains(from_station, to_station, date)`
- `get_train_info(train_query)`
- `get_seat_availability(train_query, from_station, to_station, date, travel_class, quota)`
- `get_train_live_status(train_number, date)`

Supports live RapidAPI IRCTC queries when `RAILWAY_API_KEY` is configured, and works offline out-of-the-box with a built-in workshop dataset (`KRISHNA EXP`, `SABARI EXPRESS`, `NARAYANADRI EXP`, `VENKATADRI EXP`, `RAYALASEEMA EXP`).

## Quick Start

```powershell
..\.venv\Scripts\Activate.ps1

# Scheduled trains (Hyderabad to Tirupati)
python cli.py trains --from Hyderabad --to Tirupati --date 2025-07-20

# Train route info
python cli.py info --train "KRISHNA EXP"

# Seat availability
python cli.py seats --train "KRISHNA EXP" --from Hyderabad --to Tirupati --date 2025-07-20

# Live status
python cli.py live --train-no 17230 --date 2025-07-17
```

## Workshop Prompts Tested
1. `Give me the Hyderabad to Tirupati scheduled trains list on 2025-07-20.`
2. `get the train info: KRISHNA EXP`
3. `Get seat availability of KRISHNA EXP from Hyderabad to Tirupati on 2025-07-20`
4. `Get train live status on date: 2025-07-17 train number: 17230 (SABARI EXPRESS)`

## Workshop Submission Checklist
1. Prompt 1 Cursor AI IDE screenshot (Cloudinary URL)
2. Prompt 2 Cursor AI IDE screenshot (Cloudinary URL)

## Tests

```powershell
pytest -v
```
