"""Project 4: ElevenLabs + Twilio Outbound Voice Agent — MCP Server."""

from __future__ import annotations

import os
import re
from typing import Any

import httpx
from dotenv import load_dotenv
from mcp.server.mcpserver import MCPServer

load_dotenv()

mcp = MCPServer("elevenlabs-voice-mcp")

ELEVENLABS_API_BASE = "https://api.elevenlabs.io/v1"
TWILIO_INBOUND_WEBHOOK = "https://api.us.elevenlabs.io/twilio/inbound_call"
DEFAULT_FEMALE_VOICE_ID = "21m00Tcm4TlvDq8ikWAM"  # Rachel
DEFAULT_FIRST_MESSAGE = "Hey, I’ve got some quick tech updates for you — should I go ahead?"
E164_PATTERN = re.compile(r"^\+[1-9]\d{7,14}$")

DEFAULT_SYSTEM_PROMPT = (
    "You are a confident, friendly, tech-savvy colleague making a quick call to share "
    "recent tech updates in AI, programming, and cybersecurity. Keep explanations short, "
    "clear, and jargon-free. Sound like a helpful friend, never like a sales rep."
)


def validate_e164_phone(phone_number: str) -> str:
    """Validate that a phone number is in E.164 format (e.g. +919876543210)."""
    cleaned = phone_number.strip().replace(" ", "").replace("-", "")
    if not E164_PATTERN.match(cleaned):
        raise ValueError(
            f"Phone number {phone_number!r} must be E.164 format starting with '+' (e.g. +919876543210)."
        )
    return cleaned


@mcp.tool()
def build_tech_update_agent_config(
    name: str = "Tech Update Agent",
    voice_id: str = DEFAULT_FEMALE_VOICE_ID,
    first_message: str = DEFAULT_FIRST_MESSAGE,
    system_prompt: str = DEFAULT_SYSTEM_PROMPT,
) -> dict[str, Any]:
    """Build the ElevenLabs Conversational AI agent creation payload from the workshop prompt."""
    return {
        "name": name.strip() or "Tech Update Agent",
        "conversation_config": {
            "agent": {
                "first_message": first_message.strip() or DEFAULT_FIRST_MESSAGE,
                "language": "en",
                "prompt": {
                    "prompt": system_prompt.strip() or DEFAULT_SYSTEM_PROMPT,
                    "llm": "gemini-2.0-flash",
                },
            },
            "tts": {
                "voice_id": voice_id.strip() or DEFAULT_FEMALE_VOICE_ID,
            },
        },
    }


@mcp.tool()
async def create_elevenlabs_agent(
    name: str = "Tech Update Agent",
    voice_id: str = DEFAULT_FEMALE_VOICE_ID,
    first_message: str = DEFAULT_FIRST_MESSAGE,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Create the ElevenLabs Conversational AI agent, or return a dry-run payload preview."""
    payload = build_tech_update_agent_config(
        name=name,
        voice_id=voice_id,
        first_message=first_message,
    )
    api_key = os.getenv("ELEVENLABS_API_KEY", "").strip()
    if dry_run or not api_key:
        return {
            "status": "dry_run" if dry_run else "credentials_missing",
            "message": "Set ELEVENLABS_API_KEY in .env to create the agent in ElevenLabs.",
            "payload": payload,
        }

    headers = {"xi-api-key": api_key, "Content-Type": "application/json"}
    async with httpx.AsyncClient(timeout=20.0) as client:
        resp = await client.post(
            f"{ELEVENLABS_API_BASE}/convai/agents/create",
            json=payload,
            headers=headers,
        )
        resp.raise_for_status()
        data = resp.json()
        return {"status": "created", "agent_id": data.get("agent_id", ""), "response": data}


@mcp.tool()
async def import_twilio_number(
    phone_number: str,
    label: str = "Workshop Twilio Number",
    dry_run: bool = False,
) -> dict[str, Any]:
    """Import a Twilio phone number into ElevenLabs Conversational AI."""
    e164 = validate_e164_phone(phone_number)
    api_key = os.getenv("ELEVENLABS_API_KEY", "").strip()
    sid = os.getenv("TWILIO_ACCOUNT_SID", "").strip()
    token = os.getenv("TWILIO_AUTH_TOKEN", "").strip()

    payload = {
        "provider": "twilio",
        "phone_number": e164,
        "label": label.strip() or "Workshop Twilio Number",
        "sid": sid or "<TWILIO_ACCOUNT_SID>",
        "token": token or "<TWILIO_AUTH_TOKEN>",
    }

    if dry_run or not (api_key and sid and token):
        return {
            "status": "dry_run" if dry_run else "credentials_missing",
            "twilio_webhook_url": TWILIO_INBOUND_WEBHOOK,
            "message": "Set ELEVENLABS_API_KEY, TWILIO_ACCOUNT_SID, and TWILIO_AUTH_TOKEN in .env.",
            "payload": {**payload, "token": "***" if token else "<TWILIO_AUTH_TOKEN>"},
        }

    headers = {"xi-api-key": api_key, "Content-Type": "application/json"}
    async with httpx.AsyncClient(timeout=20.0) as client:
        resp = await client.post(
            f"{ELEVENLABS_API_BASE}/convai/phone-numbers",
            json=payload,
            headers=headers,
        )
        resp.raise_for_status()
        data = resp.json()
        return {
            "status": "imported",
            "phone_number_id": data.get("phone_number_id", ""),
            "twilio_webhook_url": TWILIO_INBOUND_WEBHOOK,
            "response": data,
        }


@mcp.tool()
async def make_outbound_call(
    agent_id: str,
    agent_phone_number_id: str,
    to_number: str,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Initiate an outbound tech-update call via ElevenLabs Conversational AI + Twilio."""
    cleaned_agent = agent_id.strip()
    cleaned_phone_id = agent_phone_number_id.strip()
    if not cleaned_agent or not cleaned_phone_id:
        raise ValueError("agent_id and agent_phone_number_id are required.")
    target_number = validate_e164_phone(to_number)

    payload = {
        "agent_id": cleaned_agent,
        "agent_phone_number_id": cleaned_phone_id,
        "to_number": target_number,
    }
    api_key = os.getenv("ELEVENLABS_API_KEY", "").strip()
    if dry_run or not api_key:
        return {
            "status": "dry_run" if dry_run else "credentials_missing",
            "message": "Set ELEVENLABS_API_KEY in .env to place a live outbound call.",
            "payload": payload,
        }

    headers = {"xi-api-key": api_key, "Content-Type": "application/json"}
    async with httpx.AsyncClient(timeout=20.0) as client:
        resp = await client.post(
            f"{ELEVENLABS_API_BASE}/convai/twilio/outbound-call",
            json=payload,
            headers=headers,
        )
        resp.raise_for_status()
        data = resp.json()
        return {"status": "call_initiated", "response": data}


@mcp.tool()
def generate_elevenlabs_mcp_config(api_key: str = "${ELEVENLABS_API_KEY}") -> dict[str, Any]:
    """Return Cursor IDE MCP configuration for both official elevenlabs-mcp and this local server."""
    return {
        "mcpServers": {
            "ElevenLabs": {
                "command": "python",
                "args": ["-m", "elevenlabs_mcp", "--api-key", api_key],
            },
            "elevenlabs-voice-local": {
                "command": "python",
                "args": ["elevenlabs_voice_mcp_server.py"],
            },
        }
    }


if __name__ == "__main__":
    mcp.run()
