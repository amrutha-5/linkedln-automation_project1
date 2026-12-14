# Project 4 — ElevenLabs Voice Agent (Outbound Tech Update Caller)

MCP server, CLI, and Cursor configuration for creating an **ElevenLabs Conversational AI** outbound calling agent integrated with **Twilio** and `elevenlabs-mcp`.

## MCP Tools (`elevenlabs_voice_mcp_server.py`)
- `build_tech_update_agent_config` — constructs the Tech Update Agent config (friendly colleague tone, AI/programming/cybersecurity updates, female voice, workshop first message)
- `create_elevenlabs_agent` — creates the agent via ElevenLabs ConvAI API (or previews payload in dry-run)
- `import_twilio_number` — links your Twilio number, Account SID, and Auth Token into ElevenLabs (webhook URL: `https://api.us.elevenlabs.io/twilio/inbound_call`)
- `make_outbound_call` — triggers an outbound call via `/v1/convai/twilio/outbound-call`
- `generate_elevenlabs_mcp_config` — generates Cursor IDE MCP JSON for `elevenlabs-mcp`

## Official ElevenLabs MCP Setup (Workshop Step 4)

```powershell
pip install elevenlabs-mcp
python -m elevenlabs_mcp --api-key=YOUR_API_KEY --print
```

## Quick Start (Local Server & CLI)

```powershell
..\.venv\Scripts\Activate.ps1
Copy-Item .env.example .env

# Preview agent creation payload
python cli.py create-agent --dry-run

# Preview outbound call payload
python cli.py call --agent-id agent_123 --phone-id phone_456 --to +919876543210 --dry-run
```

## Workshop Submission Checklist
1. ElevenLabs UI conversations (call history) screenshot (Cloudinary URL)
2. Twilio UI Active phone numbers screenshot (Cloudinary URL)
3. Cursor AI IDE screenshot showing prompt & MCP tool calls (Cloudinary URL)

## Tests

```powershell
pytest -v
```
