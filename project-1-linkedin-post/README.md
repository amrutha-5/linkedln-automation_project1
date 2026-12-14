# Project 1 — LinkedIn Post Creation with Image

MCP server, CLI, and Cursor/Composio configuration to generate and publish LinkedIn posts with images for the NxtWave MCP Mega Workshop.

## Features
- **`linkedin_mcp_server.py`**: MCPServer (`mcp` 2.x) stdio server exposing:
  - `list_post_templates` — lists curated workshop templates and hashtags
  - `generate_post_prompt` — generates the exact Cursor/Composio prompt with image URL
  - `publish_linkedin_post` — builds and sends a LinkedIn UGC Post payload (with dry-run preview when credentials are absent)
  - `upload_image_to_cloudinary` — uploads a local image to Cloudinary for LinkedIn or workshop submission
- **`cli.py`**: Command-line runner for listing templates, generating prompts, and previewing/publishing posts.
- **`mcp_config.json`**: Cursor IDE MCP configuration supporting both Composio's hosted LinkedIn MCP URL and the local Python MCP server.

## Quick Start

```powershell
# From repository root (activate shared .venv)
..\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Copy and configure environment variables
Copy-Item .env.example .env

# List templates
python cli.py templates

# Preview LinkedIn image post payload (dry run)
python cli.py publish --template 1 --dry-run

# Run local MCP server (stdio)
python linkedin_mcp_server.py
```

## Cursor / Composio Prompt Example

```text
Create an image post on LinkedIn with the following text:
We’ve made it easy for you to post on LinkedIn! Choose from a set of ready-made post templates to showcase your work - just pick one that fits your style and share it with the world.
Image link: https://media-content.ccbp.in/ccbp_prod/media/misc/mcp_megaworkshop.jpeg
```

## Workshop Submission Checklist
1. Cursor AI IDE screenshot showing prompt & MCP tool calls (Cloudinary URL)
2. LinkedIn post screenshot (Cloudinary URL)
3. Direct LinkedIn Post URL

## Tests

```powershell
pytest -v
```
