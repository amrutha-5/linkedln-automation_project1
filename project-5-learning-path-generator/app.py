"""Streamlit UI for Project 5: MCP Learning Path Generator."""

from __future__ import annotations

import streamlit as st

import config
from utils import generate_offline_learning_path, run_agent_sync

st.set_page_config(page_title="MCP Learning Path Generator", page_icon="🤖", layout="wide")
st.title("Model Context Protocol (MCP) — Learning Path Generator")

if "is_generating" not in st.session_state:
    st.session_state.is_generating = False

st.sidebar.header("Configuration")
google_api_key = st.sidebar.text_input(
    "Google Gemini API Key",
    value=config.GEMINI_API_KEY,
    type="password",
)
composio_api_key = st.sidebar.text_input(
    "Composio API Key (Optional)",
    value=config.COMPOSIO_API_KEY,
    type="password",
)

st.sidebar.subheader("MCP Server URLs (Pipedream / Composio)")
youtube_mcp_url = st.sidebar.text_input(
    "YouTube MCP URL (Required for live mode)",
    value=config.YOUTUBE_MCP_URL,
    placeholder="https://backend.composio.dev/v3/mcp/.../mcp",
)

secondary_tool = st.sidebar.radio("Select Secondary Tool:", ["Drive", "Notion"])
if secondary_tool == "Drive":
    drive_mcp_url = st.sidebar.text_input(
        "Google Drive MCP URL",
        value=config.GOOGLE_DRIVE_MCP_URL,
        placeholder="Enter Google Drive MCP URL",
    )
    notion_mcp_url = None
else:
    notion_mcp_url = st.sidebar.text_input(
        "Notion MCP URL",
        value=config.NOTION_MCP_URL,
        placeholder="Enter Notion MCP URL",
    )
    drive_mcp_url = None

offline_preview = st.sidebar.checkbox("Offline Outline Preview (No API keys needed)", value=False)

st.info(
    "**Quick Guide:**\n"
    "1. Enter your Gemini API Key and YouTube MCP URL (or enable Offline Outline Preview).\n"
    "2. Choose Google Drive or Notion as your secondary MCP tool.\n"
    "3. Enter a learning goal such as `I want to learn Python basics in 5 days`."
)

st.header("Enter Your Goal")
user_goal = st.text_input(
    "Enter your learning goal:",
    placeholder="I want to learn Python basics in 5 days",
)

progress_container = st.container()
progress_bar = st.progress(0.0)


def update_progress(message: str) -> None:
    if "Setting up" in message:
        progress_bar.progress(0.15)
    elif "integration" in message:
        progress_bar.progress(0.30)
    elif "Creating AI agent" in message:
        progress_bar.progress(0.50)
    elif "Generating" in message:
        progress_bar.progress(0.75)
    elif "complete" in message.lower():
        progress_bar.progress(1.0)
    with progress_container:
        st.write(f"→ {message}")


if st.button("Generate Learning Path", type="primary", disabled=st.session_state.is_generating):
    if not user_goal.strip():
        st.warning("Please enter your learning goal.")
    elif offline_preview:
        outline = generate_offline_learning_path(user_goal)
        st.header("Learning Path Outline (Offline Preview)")
        for item in outline["plan"]:
            st.markdown(f"**Day {item['day']}:** {item['topic']} (`{item['search_query']}`)")
    elif not google_api_key.strip():
        st.error("Please enter your Gemini API key in the sidebar.")
    elif not youtube_mcp_url.strip():
        st.error("YouTube MCP URL is required in live mode.")
    elif (secondary_tool == "Drive" and not (drive_mcp_url or "").strip()) or (
        secondary_tool == "Notion" and not (notion_mcp_url or "").strip()
    ):
        st.error(f"Please enter your {secondary_tool} MCP URL in the sidebar.")
    else:
        st.session_state.is_generating = True
        try:
            result = run_agent_sync(
                google_api_key=google_api_key,
                youtube_mcp_url=youtube_mcp_url,
                drive_mcp_url=drive_mcp_url,
                notion_mcp_url=notion_mcp_url,
                composio_api_key=composio_api_key,
                user_goal=user_goal,
                progress_callback=update_progress,
            )
            st.header("Your Learning Path")
            if result and "messages" in result:
                for msg in result["messages"]:
                    st.markdown(f"📚 {msg.content}")
            else:
                st.error("No results were generated. Please try again.")
        except Exception as exc:
            st.error(f"An error occurred: {exc}")
        finally:
            st.session_state.is_generating = False
