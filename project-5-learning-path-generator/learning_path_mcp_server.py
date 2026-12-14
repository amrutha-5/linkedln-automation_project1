"""Local MCP server exposing Project 5 Learning Path tools."""

from __future__ import annotations

from typing import Any

from mcp.server.mcpserver import MCPServer

from utils import build_learning_path_prompt, build_tools_config, generate_offline_learning_path

mcp = MCPServer("learning-path-generator-mcp")


@mcp.tool()
def plan_learning_path(user_goal: str) -> dict[str, Any]:
    """Generate a structured day-wise learning path outline for a user goal."""
    return generate_offline_learning_path(user_goal)


@mcp.tool()
def get_agent_prompt(user_goal: str) -> str:
    """Build the full Gemini + MCP agent prompt for a learning goal."""
    return build_learning_path_prompt(user_goal)


@mcp.tool()
def preview_mcp_client_config(
    youtube_mcp_url: str,
    drive_mcp_url: str = "",
    notion_mcp_url: str = "",
    composio_api_key: str = "",
) -> dict[str, Any]:
    """Preview MultiServerMCPClient streamable_http configuration."""
    return build_tools_config(
        youtube_mcp_url=youtube_mcp_url,
        drive_mcp_url=drive_mcp_url or None,
        notion_mcp_url=notion_mcp_url or None,
        composio_api_key=composio_api_key,
    )


if __name__ == "__main__":
    mcp.run()
