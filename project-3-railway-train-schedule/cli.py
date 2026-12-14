"""CLI helper for Project 3: Railway Train Schedule."""

from __future__ import annotations

import argparse
import asyncio
import json

from railway_mcp_server import (
    get_scheduled_trains,
    get_seat_availability,
    get_train_info,
    get_train_live_status,
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Indian Railway MCP CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    trains_cmd = sub.add_parser("trains", help="List scheduled trains between stations")
    trains_cmd.add_argument("--from", dest="from_station", required=True)
    trains_cmd.add_argument("--to", dest="to_station", required=True)
    trains_cmd.add_argument("--date", required=True)

    info_cmd = sub.add_parser("info", help="Get train route and schedule")
    info_cmd.add_argument("--train", required=True)

    seats_cmd = sub.add_parser("seats", help="Check seat availability")
    seats_cmd.add_argument("--train", required=True)
    seats_cmd.add_argument("--from", dest="from_station", default="HYB")
    seats_cmd.add_argument("--to", dest="to_station", default="TPTY")
    seats_cmd.add_argument("--date", default="2025-07-20")
    seats_cmd.add_argument("--class", dest="travel_class", default="SL")

    live_cmd = sub.add_parser("live", help="Get live running status")
    live_cmd.add_argument("--train-no", required=True)
    live_cmd.add_argument("--date", required=True)

    args = parser.parse_args()

    if args.command == "trains":
        out = asyncio.run(get_scheduled_trains(args.from_station, args.to_station, args.date))
    elif args.command == "info":
        out = asyncio.run(get_train_info(args.train))
    elif args.command == "seats":
        out = asyncio.run(
            get_seat_availability(
                args.train, args.from_station, args.to_station, args.date, args.travel_class
            )
        )
    else:
        out = asyncio.run(get_train_live_status(args.train_no, args.date))

    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
