# MCP Mega Workshop — 5 Projects

Complete runnable Python MCP implementations, Cursor/Composio MCP configurations, setup guides, and automated tests for all 5 projects from the **NxtWave MCP Mega Workshop**.

## Projects

| # | Project | Folder | Description |
|---|---------|--------|-------------|
| 1 | LinkedIn Post Creation with Image | [`project-1-linkedin-post`](./project-1-linkedin-post) | MCP server & CLI to create LinkedIn image posts using workshop templates, LinkedIn REST API, and Composio/Pipedream configs |
| 2 | Gmail Cover Letter Automation | [`project-2-gmail-cover-letter`](./project-2-gmail-cover-letter) | LinkedIn profile + Gmail MCP integration to draft tailored job cover letters and send emails |
| 3 | Railway Train Schedule | [`project-3-railway-train-schedule`](./project-3-railway-train-schedule) | Indian Railway MCP server exposing `get_scheduled_trains`, `get_train_info`, `get_seat_availability`, and `get_train_live_status` |
| 4 | ElevenLabs Voice Agent | [`project-4-elevenlabs-voice-agent`](./project-4-elevenlabs-voice-agent) | Tech-news outbound calling agent with ElevenLabs Conversational AI, Twilio webhook config, and `elevenlabs-mcp` integration |
| 5 | Learning Path Generator | [`project-5-learning-path-generator`](./project-5-learning-path-generator) | Streamlit + Gemini AI app integrated with YouTube, Google Drive, and Notion MCP servers (based on `revanthgopi-nw/mcp-learning-path-demo`) |

## Quick Setup (Local Python Environment)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Then navigate into any project folder, install its `requirements.txt`, configure `.env`, and run its tests or server.
