"""CLI helper for Project 1: LinkedIn Post Creation with Image."""

from __future__ import annotations

import argparse
import asyncio
import json

from linkedin_mcp_server import generate_post_prompt, list_post_templates, publish_linkedin_post
from templates import DEFAULT_IMAGE_URL


def main() -> None:
    parser = argparse.ArgumentParser(description="LinkedIn Post MCP CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("templates", help="List available workshop post templates")

    prompt_cmd = sub.add_parser("prompt", help="Generate Cursor/Composio MCP prompt")
    prompt_cmd.add_argument("--template", default="1", help="Template ID (1-10)")
    prompt_cmd.add_argument("--text", default="", help="Custom post text")
    prompt_cmd.add_argument("--image", default=DEFAULT_IMAGE_URL, help="Image URL")

    pub_cmd = sub.add_parser("publish", help="Publish or preview a LinkedIn image post")
    pub_cmd.add_argument("--template", default="1", help="Template ID (1-10)")
    pub_cmd.add_argument("--text", default="", help="Custom post text")
    pub_cmd.add_argument("--image", default=DEFAULT_IMAGE_URL, help="Image URL")
    pub_cmd.add_argument("--dry-run", action="store_true", help="Preview payload without posting")

    args = parser.parse_args()

    if args.command == "templates":
        print(json.dumps(list_post_templates(), indent=2))
    elif args.command == "prompt":
        print(json.dumps(generate_post_prompt(args.template, args.text, args.image), indent=2))
    elif args.command == "publish":
        prompt_data = generate_post_prompt(args.template, args.text, args.image)
        result = asyncio.run(
            publish_linkedin_post(
                text=prompt_data["post_text"],
                image_url=prompt_data["image_url"],
                dry_run=args.dry_run,
            )
        )
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
