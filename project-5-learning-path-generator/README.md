# Project 5 — Learning Path Generator (Gemini + YouTube/Drive/Notion MCP)

Streamlit web application and MCP tooling (based on `revanthgopi-nw/mcp-learning-path-demo`) that generates day-wise learning paths using **Gemini AI** and **YouTube / Google Drive / Notion** MCP servers.

## Files
- `app.py` — Streamlit UI with Gemini & MCP URL sidebar configuration, offline outline preview, and live agent execution
- `utils.py` — `MultiServerMCPClient` + LangGraph ReAct agent setup and offline day-wise planner
- `prompt.py` — Workshop day-wise learning path system prompt
- `config.py` — Loads `GEMINI_API_KEY`, `YOUTUBE_MCP_URL`, `GOOGLE_DRIVE_MCP_URL`, `NOTION_MCP_URL`, and `COMPOSIO_API_KEY` from `.env`
- `learning_path_mcp_server.py` — Local `MCPServer` (`mcp` 2.x) exposing planning & config tools
- `mcp_config.json` — Composio/Pipedream & local MCP configuration

## Quick Start

```powershell
..\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env

# Run Streamlit UI (http://localhost:8501)
python -m streamlit run app.py
```

## Workshop Submission Checklist
1. Cursor/VS Code IDE screenshot showing project files (Cloudinary URL)
2. Streamlit UI screenshot showing user input (Cloudinary URL)
3. Streamlit UI screenshot showing generated learning path result (Cloudinary URL)

## Tests

```powershell
pytest -v
```
