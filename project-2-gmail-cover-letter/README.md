# Project 2 — Gmail Cover Letter Automation

MCP server, CLI, and Cursor/Composio configuration combining **LinkedIn** and **Gmail** to fetch profile details, draft a short tailored cover letter, and send it via email.

## Features
- **`gmail_linkedin_mcp_server.py`**: MCPServer (`mcp` 2.x) stdio server exposing:
  - `get_linkedin_profile` — fetches LinkedIn `/v2/userinfo` (or loads `sample_profile.json`)
  - `generate_cover_letter` — writes a concise cover letter for the target company and role
  - `send_gmail_message` — sends via Gmail REST API or Gmail SMTP (with safe dry-run preview)
  - `apply_with_cover_letter` — executes the full workshop workflow end to end
- **`mcp_config.json`**: Cursor IDE configuration for Composio `gmail` + `linkedin` MCP URLs and the local Python server.

## Quick Start

```powershell
..\.venv\Scripts\Activate.ps1
Copy-Item .env.example .env

# Preview cover letter + email send (dry run)
python cli.py apply --company Google --to example@gmail.com --dry-run

# Run MCP server (stdio)
python gmail_linkedin_mcp_server.py
```

## Cursor / Composio Prompt Examples

1. `Get my LinkedIn profile details`
2. `Get my details from LinkedIn, apply for a job at Google, write a short cover letter, and send everything to example@gmail.com`

## Workshop Submission Checklist
1. Prompt 1 Cursor AI IDE screenshot (prompt & MCP tool calls, Cloudinary URL)
2. Prompt 2 Cursor AI IDE screenshot (prompt & MCP tool calls, Cloudinary URL)

## Tests

```powershell
pytest -v
```
