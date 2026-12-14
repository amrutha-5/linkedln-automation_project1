"""Curated LinkedIn post templates and media defaults for Project 1."""

DEFAULT_IMAGE_URL = "https://media-content.ccbp.in/ccbp_prod/media/misc/mcp_megaworkshop.jpeg"

DEFAULT_SAMPLE_TEXT = (
    "We’ve made it easy for you to post on LinkedIn! Choose from a set of "
    "ready-made post templates to showcase your work - just pick one that fits "
    "your style and share it with the world."
)

WORKSHOP_HASHTAGS = (
    "#mcpmegaworkshop #nxtwavemegaworkshop #ccbpacademy #nxtwaveacademy "
    "#MCP #AIWorkflows #FutureReady #StudentBuilders #TechWithImpact"
)

POST_TEMPLATES: list[dict[str, str]] = [
    {
        "id": "1",
        "title": "The Game-Changer Moment",
        "body": (
            "Just attended the MCP Mega Workshop by NxtWave — and it was an absolute "
            "game-changer! I built an AI assistant that can send emails, post on "
            "LinkedIn, and trigger real actions — using just prompts. Tools like "
            "Cursor IDE & Pipedream made it feel like magic, but this is the future "
            "of tech. This post? Yep, created by my assistant."
        ),
    },
    {
        "id": "2",
        "title": "From Learner to Builder",
        "body": (
            "From learning AI to building with it — all in just 3 hours. Thanks to "
            "the MCP Mega Workshop by NxtWave, I now know how to integrate AI with "
            "real tools like Gmail and Calendar and create workflows using just "
            "English prompts. This wasn’t just theory — it was hands-on, real-world "
            "building. Feeling empowered, inspired, and future-ready!"
        ),
    },
    {
        "id": "3",
        "title": "Future-Ready Skills Unlocked",
        "body": (
            "Today’s highlight? Learning one of the most future-ready skills — MCP "
            "(Model Context Protocols). The MCP Mega Workshop by NxtWave was packed "
            "with practical learning: AI x Real Tools Integration, Cursor, Pipedream, "
            "MCP Servers, Real-time AI workflows. Can't wait to take this further."
        ),
    },
    {
        "id": "4",
        "title": "AI Isn't Just a Buzzword Anymore",
        "body": (
            "At the MCP Mega Workshop organised by NxtWave, I created an AI assistant "
            "that interacts with Gmail, LinkedIn, and more — using simple prompts. "
            "There’s no better way to learn than by building. Thanks to NxtWave for "
            "this incredible hands-on experience!"
        ),
    },
    {
        "id": "5",
        "title": "Tech Made Tangible",
        "body": (
            "Still processing what an amazing learning experience the MCP Mega "
            "Workshop was! Built an AI agent. Created workflows. Triggered actions. "
            "And I did it all hands-on — not just watch, but build. The best part? "
            "This very post is powered by the assistant I built."
        ),
    },
    {
        "id": "6",
        "title": "What I Built in 3 Hours",
        "body": (
            "3 hours. That’s all it took to learn how to build an AI assistant that "
            "can talk to apps and automate workflows. Thanks to NxtWave’s MCP Mega "
            "Workshop, I worked with cutting-edge tools like Cursor and Pipedream — "
            "and the possibilities now feel endless. Proud to be a part of this."
        ),
    },
    {
        "id": "7",
        "title": "Innovation in Action",
        "body": (
            "Workshops are good. But building something real? That’s rare. At the "
            "MCP Mega Workshop, I created my first AI-powered agent using tools "
            "trusted by companies like OpenAI and Stripe. MCP is the future — and I "
            "just took my first step into it. This post? Made by my agent. Thanks NxtWave!"
        ),
    },
    {
        "id": "8",
        "title": "I Built My Own AI Agent!",
        "body": (
            "Still can’t believe I created my own AI agent that works with Gmail, "
            "LinkedIn & more — all during the MCP Mega Workshop by NxtWave! From "
            "understanding how AI talks to tools to making it all work — I got to "
            "build, break, and learn. And that’s how this post happened."
        ),
    },
    {
        "id": "9",
        "title": "Tools of Tomorrow, Today",
        "body": (
            "Hands-on with Cursor. Automating tasks with Pipedream. Understanding AI "
            "workflows through MCP. The MCP Mega Workshop wasn’t just about learning. "
            "It was about doing. And that’s what makes it so powerful. Thanks a lot "
            "NxtWave for bringing this workshop!"
        ),
    },
    {
        "id": "10",
        "title": "Why This Workshop Mattered",
        "body": (
            "Why was the MCP Mega Workshop a big deal? Because it taught me how to "
            "use AI the way companies do — to actually get work done. From prompts to "
            "real actions like posting, emailing, scheduling — I built a working "
            "project in just a few hours. Future-ready? Absolutely."
        ),
    },
]


def get_template_text(template_id: str, include_hashtags: bool = True) -> str:
    """Return formatted post text for a given template ID (1-10)."""
    for item in POST_TEMPLATES:
        if item["id"] == str(template_id).strip():
            if include_hashtags:
                return f"{item['body']}\n\n{WORKSHOP_HASHTAGS}"
            return item["body"]
    raise ValueError(f"Unknown template_id: {template_id!r}. Valid IDs: 1-{len(POST_TEMPLATES)}")
