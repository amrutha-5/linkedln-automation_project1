"""Project 2: Gmail + LinkedIn Cover Letter Automation — MCP Server."""

from __future__ import annotations

import base64
from email.message import EmailMessage
import json
import os
from pathlib import Path
import re
import smtplib
from typing import Any

import httpx
from dotenv import load_dotenv
from mcp.server.mcpserver import MCPServer

load_dotenv()

mcp = MCPServer("gmail-cover-letter-mcp")

DEFAULT_PROFILE_PATH = Path(__file__).resolve().parent / "sample_profile.json"
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_email(address: str) -> str:
    """Validate basic email address format."""
    cleaned = address.strip()
    if not EMAIL_PATTERN.match(cleaned):
        raise ValueError(f"Invalid email address: {address!r}")
    return cleaned


def load_local_profile(profile_path: str | Path = DEFAULT_PROFILE_PATH) -> dict[str, Any]:
    """Load LinkedIn-style profile data from a local JSON file."""
    path = Path(profile_path)
    if not path.is_file():
        raise FileNotFoundError(f"Profile JSON not found: {path}")
    with path.open("r", encoding="utf-8") as fp:
        return json.load(fp)


def encode_gmail_raw_message(to_email: str, subject: str, body: str, sender: str = "me") -> str:
    """Build a base64url-encoded RFC 2822 email payload for Gmail API users.messages.send."""
    recipient = validate_email(to_email)
    if not subject.strip():
        raise ValueError("Email subject cannot be empty.")
    if not body.strip():
        raise ValueError("Email body cannot be empty.")

    msg = EmailMessage()
    msg["To"] = recipient
    msg["From"] = sender
    msg["Subject"] = subject.strip()
    msg.set_content(body.strip())

    raw_bytes = msg.as_bytes()
    return base64.urlsafe_b64encode(raw_bytes).decode("ascii")


@mcp.tool()
async def get_linkedin_profile(profile_json_path: str = "") -> dict[str, Any]:
    """Fetch LinkedIn userinfo via LinkedIn API when LINKEDIN_ACCESS_TOKEN is set, else load local profile."""
    token = os.getenv("LINKEDIN_ACCESS_TOKEN", "").strip()
    if token:
        headers = {"Authorization": f"Bearer {token}"}
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get("https://api.linkedin.com/v2/userinfo", headers=headers)
            resp.raise_for_status()
            data = resp.json()
            return {
                "source": "linkedin_api",
                "name": data.get("name", ""),
                "email": data.get("email", ""),
                "headline": data.get("headline", "AI & Software Builder"),
                "skills": [],
                "experience_summary": "Fetched from LinkedIn OpenID userinfo endpoint.",
            }

    path = Path(profile_json_path) if profile_json_path.strip() else DEFAULT_PROFILE_PATH
    profile = load_local_profile(path)
    profile["source"] = "local_profile_json"
    return profile


@mcp.tool()
def generate_cover_letter(
    company_name: str,
    role_title: str = "Software Engineer",
    profile: dict[str, Any] | None = None,
) -> dict[str, str]:
    """Draft a short, tailored cover letter for a target company from LinkedIn profile details."""
    company = company_name.strip()
    if not company:
        raise ValueError("company_name cannot be empty.")
    role = role_title.strip() or "Software Engineer"
    prof = profile or load_local_profile(DEFAULT_PROFILE_PATH)

    name = prof.get("name", "Applicant")
    headline = prof.get("headline", "Software Builder")
    skills = ", ".join(prof.get("skills", [])[:5]) or "Python, APIs, and AI Workflows"
    summary = prof.get("experience_summary", "Building practical AI and backend integrations.")
    portfolio = prof.get("portfolio_url", "")

    subject = f"Application for {role} at {company} — {name}"
    body_lines = [
        f"Dear {company} Hiring Team,",
        "",
        f"I am excited to apply for the {role} position at {company}. As a {headline}, "
        f"I bring hands-on experience in {skills}.",
        "",
        f"{summary}",
        "",
        f"I would welcome the opportunity to contribute to {company}'s engineering goals "
        "and discuss how my background aligns with your team.",
        "",
        "Best regards,",
        name,
    ]
    if portfolio:
        body_lines.append(portfolio)

    return {
        "company": company,
        "role": role,
        "subject": subject,
        "cover_letter": "\n".join(body_lines),
    }


@mcp.tool()
async def send_gmail_message(
    to_email: str,
    subject: str,
    body: str,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Send an email via Gmail REST API or Gmail SMTP, or preview payload in dry-run mode."""
    recipient = validate_email(to_email)
    sender = os.getenv("GMAIL_SENDER_EMAIL", "").strip() or "me"
    gmail_token = os.getenv("GMAIL_ACCESS_TOKEN", "").strip()
    gmail_app_password = os.getenv("GMAIL_APP_PASSWORD", "").strip()

    raw_message = encode_gmail_raw_message(recipient, subject, body, sender=sender)

    if dry_run or (not gmail_token and not (sender != "me" and gmail_app_password)):
        return {
            "status": "dry_run" if dry_run else "credentials_missing",
            "to": recipient,
            "subject": subject.strip(),
            "message": (
                "Dry-run preview generated. Set GMAIL_ACCESS_TOKEN (or GMAIL_SENDER_EMAIL + "
                "GMAIL_APP_PASSWORD) in .env to send via Gmail."
            ),
            "raw_length": len(raw_message),
        }

    if gmail_token:
        headers = {
            "Authorization": f"Bearer {gmail_token}",
            "Content-Type": "application/json",
        }
        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.post(
                "https://gmail.googleapis.com/gmail/v1/users/me/messages/send",
                json={"raw": raw_message},
                headers=headers,
            )
            resp.raise_for_status()
            data = resp.json()
            return {"status": "sent_via_gmail_api", "id": data.get("id", ""), "to": recipient}

    msg = EmailMessage()
    msg["To"] = recipient
    msg["From"] = sender
    msg["Subject"] = subject.strip()
    msg.set_content(body.strip())
    with smtplib.SMTP("smtp.gmail.com", 587, timeout=20) as smtp:
        smtp.starttls()
        smtp.login(sender, gmail_app_password)
        smtp.send_message(msg)
    return {"status": "sent_via_smtp", "to": recipient, "subject": subject.strip()}


@mcp.tool()
async def apply_with_cover_letter(
    company_name: str,
    recipient_email: str,
    role_title: str = "Software Engineer",
    dry_run: bool = False,
) -> dict[str, Any]:
    """End-to-end flow: fetch LinkedIn details, generate cover letter, and send via Gmail."""
    profile = await get_linkedin_profile()
    draft = generate_cover_letter(company_name=company_name, role_title=role_title, profile=profile)
    delivery = await send_gmail_message(
        to_email=recipient_email,
        subject=draft["subject"],
        body=draft["cover_letter"],
        dry_run=dry_run,
    )
    return {
        "profile_source": profile.get("source", "unknown"),
        "applicant": profile.get("name", ""),
        "draft": draft,
        "delivery": delivery,
    }


if __name__ == "__main__":
    mcp.run()
