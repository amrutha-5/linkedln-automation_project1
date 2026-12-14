"""Configuration loader for Project 5: Learning Path Generator."""

from __future__ import annotations

import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
YOUTUBE_MCP_URL = os.getenv("YOUTUBE_MCP_URL", "").strip()
GOOGLE_DRIVE_MCP_URL = os.getenv("GOOGLE_DRIVE_MCP_URL", "").strip()
NOTION_MCP_URL = os.getenv("NOTION_MCP_URL", "").strip()
COMPOSIO_API_KEY = os.getenv("COMPOSIO_API_KEY", "").strip()
