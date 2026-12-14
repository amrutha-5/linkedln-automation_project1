"""CLI helper for Project 4: ElevenLabs + Twilio Voice Agent."""

from __future__ import annotations

import argparse
import asyncio
import json

from elevenlabs_voice_mcp_server import (
    create_elevenlabs_agent,
    generate_elevenlabs_mcp_config,
    import_twilio_number,
    make_outbound_call,
)


def main() -> None:
    parser = argparse.ArgumentParser(description="ElevenLabs Voice Agent MCP CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    agent_cmd = sub.add_parser("create-agent", help="Create or preview Tech Update Agent")
    agent_cmd.add_argument("--name", default="Tech Update Agent")
    agent_cmd.add_argument("--dry-run", action="store_true")

    num_cmd = sub.add_parser("import-number", help="Import Twilio number into ElevenLabs")
    num_cmd.add_argument("--phone", required=True, help="E.164 Twilio phone number")
    num_cmd.add_argument("--label", default="Workshop Twilio Number")
    num_cmd.add_argument("--dry-run", action="store_true")

    call_cmd = sub.add_parser("call", help="Make or preview an outbound call")
    call_cmd.add_argument("--agent-id", required=True)
    call_cmd.add_argument("--phone-id", required=True)
    call_cmd.add_argument("--to", required=True, help="Recipient E.164 phone number")
    call_cmd.add_argument("--dry-run", action="store_true")

    sub.add_parser("mcp-config", help="Print Cursor MCP config JSON")

    args = parser.parse_args()

    if args.command == "create-agent":
        out = asyncio.run(create_elevenlabs_agent(name=args.name, dry_run=args.dry_run))
    elif args.command == "import-number":
        out = asyncio.run(
            import_twilio_number(phone_number=args.phone, label=args.label, dry_run=args.dry_run)
        )
    elif args.command == "call":
        out = asyncio.run(
            make_outbound_call(
                agent_id=args.agent_id,
                agent_phone_number_id=args.phone_id,
                to_number=args.to,
                dry_run=args.dry_run,
            )
        )
    else:
        out = generate_elevenlabs_mcp_config()

    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
