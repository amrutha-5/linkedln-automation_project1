"""Project 1: LinkedIn Post Creation with Image — MCP Server."""

from __future__ import annotations

import os
from typing import Any
from urllib.parse import urlparse

import httpx
from dotenv import load_dotenv
from mcp.server.mcpserver import MCPServer

from templates import DEFAULT_IMAGE_URL, POST_TEMPLATES, WORKSHOP_HASHTAGS, get_template_text

load_dotenv()

mcp = MCPServer("linkedin-post-mcp")

LINKEDIN_API_BASE = "https://api.linkedin.com/v2"


def validate_image_url(image_url: str) -> str:
    """Validate that an image URL uses http or https and has a host."""
    cleaned = image_url.strip()
    parsed = urlparse(cleaned)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError(f"Invalid image URL: {image_url!r}")
    return cleaned


def build_ugc_post_payload(
    text: str,
    image_url: str = DEFAULT_IMAGE_URL,
    author_urn: str = "urn:li:person:ME",
    visibility: str = "PUBLIC",
) -> dict[str, Any]:
    """Build a LinkedIn UGC Post JSON payload with an attached image link."""
    cleaned_text = text.strip()
    if not cleaned_text:
        raise ValueError("Post text cannot be empty.")
    validated_url = validate_image_url(image_url)
    allowed_visibility = {"PUBLIC", "CONNECTIONS"}
    vis = visibility.upper().strip()
    if vis not in allowed_visibility:
        raise ValueError(f"Unsupported visibility {visibility!r}; choose from {sorted(allowed_visibility)}")

    return {
        "author": author_urn,
        "lifecycleState": "PUBLISHED",
        "specificContent": {
            "com.linkedin.ugc.ShareContent": {
                "shareCommentary": {"text": cleaned_text},
                "shareMediaCategory": "ARTICLE",
                "media": [
                    {
                        "status": "READY",
                        "originalUrl": validated_url,
                        "title": {"text": "MCP Mega Workshop Project"},
                    }
                ],
            }
        },
        "visibility": {"com.linkedin.ugc.MemberNetworkVisibility": vis},
    }


@mcp.tool()
def list_post_templates() -> list[dict[str, str]]:
    """List curated LinkedIn post templates from the NxtWave MCP Mega Workshop."""
    return [
        {
            "id": item["id"],
            "title": item["title"],
            "preview": item["body"][:90] + "...",
            "hashtags": WORKSHOP_HASHTAGS,
        }
        for item in POST_TEMPLATES
    ]


@mcp.tool()
def generate_post_prompt(
    template_id: str = "1",
    custom_text: str = "",
    image_url: str = DEFAULT_IMAGE_URL,
) -> dict[str, str]:
    """Generate the exact Cursor/Composio MCP prompt for creating a LinkedIn image post."""
    post_text = custom_text.strip() if custom_text.strip() else get_template_text(template_id)
    validated_url = validate_image_url(image_url)
    prompt = (
        "Create an image post on LinkedIn with the following text:\n"
        f"{post_text}\n"
        f"Image link: {validated_url}"
    )
    return {
        "post_text": post_text,
        "image_url": validated_url,
        "cursor_prompt": prompt,
    }


@mcp.tool()
async def publish_linkedin_post(
    text: str,
    image_url: str = DEFAULT_IMAGE_URL,
    visibility: str = "PUBLIC",
    dry_run: bool = False,
) -> dict[str, Any]:
    """Publish a LinkedIn post with image via LinkedIn API, or preview payload in dry-run mode."""
    token = os.getenv("LINKEDIN_ACCESS_TOKEN", "").strip()
    author_urn = os.getenv("LINKEDIN_AUTHOR_URN", "urn:li:person:ME").strip() or "urn:li:person:ME"
    payload = build_ugc_post_payload(
        text=text,
        image_url=image_url,
        author_urn=author_urn,
        visibility=visibility,
    )

    if dry_run or not token:
        return {
            "status": "dry_run" if dry_run else "credentials_missing",
            "message": (
                "Dry-run preview generated. Set LINKEDIN_ACCESS_TOKEN and LINKEDIN_AUTHOR_URN "
                "in .env (or use Composio/Pipedream MCP) to publish live."
            ),
            "payload": payload,
        }

    headers = {
        "Authorization": f"Bearer {token}",
        "X-Restli-Protocol-Version": "2.0.0",
        "Content-Type": "application/json",
    }
    async with httpx.AsyncClient(timeout=20.0) as client:
        resp = await client.post(f"{LINKEDIN_API_BASE}/ugcPosts", json=payload, headers=headers)
        resp.raise_for_status()
        post_id = resp.headers.get("x-restli-id") or resp.json().get("id", "")
        return {
            "status": "published",
            "post_id": post_id,
            "image_url": image_url,
            "response": resp.json() if resp.content else {},
        }


@mcp.tool()
async def upload_image_to_cloudinary(image_path: str) -> dict[str, str]:
    """Upload a local image to Cloudinary using an unsigned preset and return its Original URL."""
    cloud_name = os.getenv("CLOUDINARY_CLOUD_NAME", "").strip()
    upload_preset = os.getenv("CLOUDINARY_UPLOAD_PRESET", "").strip()
    if not cloud_name or not upload_preset:
        raise ValueError("Set CLOUDINARY_CLOUD_NAME and CLOUDINARY_UPLOAD_PRESET in .env first.")
    if not os.path.isfile(image_path):
        raise FileNotFoundError(f"Image file not found: {image_path}")

    url = f"https://api.cloudinary.com/v1_1/{cloud_name}/image/upload"
    with open(image_path, "rb") as fp:
        files = {"file": fp}
        data = {"upload_preset": upload_preset}
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(url, data=data, files=files)
            resp.raise_for_status()
            body = resp.json()
            return {
                "public_id": body.get("public_id", ""),
                "secure_url": body.get("secure_url", ""),
            }


if __name__ == "__main__":
    mcp.run()
