"""CLI helper for Project 2: Gmail + LinkedIn Cover Letter Automation."""

from __future__ import annotations

import argparse
import asyncio
import json

from gmail_linkedin_mcp_server import (
    apply_with_cover_letter,
    generate_cover_letter,
    get_linkedin_profile,
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Gmail + LinkedIn MCP CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("profile", help="Fetch or load LinkedIn profile details")

    draft_cmd = sub.add_parser("draft", help="Generate a tailored cover letter")
    draft_cmd.add_argument("--company", required=True, help="Target company name")
    draft_cmd.add_argument("--role", default="Software Engineer", help="Target role title")

    send_cmd = sub.add_parser("apply", help="Fetch profile, draft cover letter, and send via Gmail")
    send_cmd.add_argument("--company", required=True, help="Target company name")
    send_cmd.add_argument("--to", required=True, help="Recipient email address")
    send_cmd.add_argument("--role", default="Software Engineer", help="Target role title")
    send_cmd.add_argument("--dry-run", action="store_true", help="Preview email without sending")

    args = parser.parse_args()

    if args.command == "profile":
        print(json.dumps(asyncio.run(get_linkedin_profile()), indent=2))
    elif args.command == "draft":
        profile = asyncio.run(get_linkedin_profile())
        print(json.dumps(generate_cover_letter(args.company, args.role, profile), indent=2))
    elif args.command == "apply":
        res = asyncio.run(
            apply_with_cover_letter(
                company_name=args.company,
                recipient_email=args.to,
                role_title=args.role,
                dry_run=args.dry_run,
            )
        )
        print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
