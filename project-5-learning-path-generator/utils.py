"""Agent setup, MCP tool configuration, and offline planner for Project 5."""

from __future__ import annotations

import asyncio
import re
from typing import Any, Callable, Optional

from prompt import USER_GOAL_PROMPT


def extract_days_from_goal(user_goal: str, default_days: int = 5) -> int:
    """Extract requested day count from a learning goal string (clamped 1..14)."""
    match = re.search(r"\b(\d+)\s*(?:day|days)\b", user_goal, flags=re.IGNORECASE)
    if not match:
        return default_days
    days = int(match.group(1))
    return max(1, min(days, 14))


def build_tools_config(
    youtube_mcp_url: str,
    drive_mcp_url: Optional[str] = None,
    notion_mcp_url: Optional[str] = None,
    composio_api_key: str = "",
) -> dict[str, dict[str, Any]]:
    """Build MultiServerMCPClient configuration for YouTube and Drive/Notion MCP servers."""
    yt = youtube_mcp_url.strip()
    if not yt:
        raise ValueError("YouTube MCP URL is required.")

    headers = {"x-api-key": composio_api_key.strip()} if composio_api_key.strip() else {}

    def _entry(url: str) -> dict[str, Any]:
        cfg: dict[str, Any] = {"url": url.strip(), "transport": "streamable_http"}
        if headers:
            cfg["headers"] = headers
        return cfg

    tools_config: dict[str, dict[str, Any]] = {"youtube": _entry(yt)}
    if drive_mcp_url and drive_mcp_url.strip():
        tools_config["drive"] = _entry(drive_mcp_url)
    if notion_mcp_url and notion_mcp_url.strip():
        tools_config["notion"] = _entry(notion_mcp_url)
    return tools_config


def build_learning_path_prompt(user_goal: str) -> str:
    """Combine the user's goal with the structured workshop prompt."""
    goal = user_goal.strip()
    if not goal:
        raise ValueError("user_goal cannot be empty.")
    return f"User Goal: {goal}\n{USER_GOAL_PROMPT}"


def generate_offline_learning_path(user_goal: str) -> dict[str, Any]:
    """Generate a structured day-wise learning path outline without external API calls."""
    goal = user_goal.strip()
    if not goal:
        raise ValueError("user_goal cannot be empty.")
    days = extract_days_from_goal(goal)
    stages = [
        "Core Concepts & Environment Setup",
        "Fundamentals & Syntax Walkthrough",
        "Hands-On Mini Exercises",
        "Building a Real-World Project",
        "Review, Testing & Next Steps",
    ]
    plan = []
    for day in range(1, days + 1):
        stage_title = stages[(day - 1) % len(stages)]
        plan.append(
            {
                "day": day,
                "topic": f"{stage_title} for '{goal}'",
                "search_query": f"{goal} {stage_title} tutorial",
            }
        )
    return {"goal": goal, "days": days, "plan": plan}


def initialize_model(google_api_key: str) -> Any:
    """Initialize Gemini model via langchain-google-genai."""
    from langchain_google_genai import ChatGoogleGenerativeAI

    return ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=google_api_key,
    )


async def setup_agent_with_tools(
    google_api_key: str,
    youtube_mcp_url: str,
    drive_mcp_url: Optional[str] = None,
    notion_mcp_url: Optional[str] = None,
    composio_api_key: str = "",
    progress_callback: Optional[Callable[[str], None]] = None,
) -> Any:
    """Set up the LangGraph ReAct agent connected to YouTube and Drive/Notion MCP servers."""
    from langchain_mcp_adapters.client import MultiServerMCPClient
    from langgraph.prebuilt import create_react_agent

    if progress_callback:
        progress_callback("Setting up agent with tools...")

    tools_config = build_tools_config(
        youtube_mcp_url=youtube_mcp_url,
        drive_mcp_url=drive_mcp_url,
        notion_mcp_url=notion_mcp_url,
        composio_api_key=composio_api_key,
    )
    if "drive" in tools_config and progress_callback:
        progress_callback("Added Google Drive integration...")
    if "notion" in tools_config and progress_callback:
        progress_callback("Added Notion integration...")

    if progress_callback:
        progress_callback("Initializing MCP client and loading tools...")
    mcp_client = MultiServerMCPClient(tools_config)
    tools = await mcp_client.get_tools()

    if progress_callback:
        progress_callback("Creating AI agent...")
    model = initialize_model(google_api_key)
    agent = create_react_agent(model, tools)

    if progress_callback:
        progress_callback("Setup complete! Starting to generate learning path...")
    return agent


def run_agent_sync(
    google_api_key: str,
    youtube_mcp_url: str,
    drive_mcp_url: Optional[str] = None,
    notion_mcp_url: Optional[str] = None,
    composio_api_key: str = "",
    user_goal: str = "",
    progress_callback: Optional[Callable[[str], None]] = None,
) -> dict[str, Any]:
    """Synchronously run the learning path LangGraph MCP agent."""
    from langchain_core.messages import HumanMessage
    from langchain_core.runnables import RunnableConfig

    async def _run() -> dict[str, Any]:
        agent = await setup_agent_with_tools(
            google_api_key=google_api_key,
            youtube_mcp_url=youtube_mcp_url,
            drive_mcp_url=drive_mcp_url,
            notion_mcp_url=notion_mcp_url,
            composio_api_key=composio_api_key,
            progress_callback=progress_callback,
        )
        prompt = build_learning_path_prompt(user_goal)
        if progress_callback:
            progress_callback("Generating your learning path...")
        result = await agent.ainvoke(
            {"messages": [HumanMessage(content=prompt)]},
            config=RunnableConfig(recursion_limit=100),
        )
        if progress_callback:
            progress_callback("Learning path generation complete!")
        return result

    return asyncio.run(_run())
