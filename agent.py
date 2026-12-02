import os
import json
import smtplib
import ssl
import urllib.request
import urllib.parse
from email.message import EmailMessage
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

CHANNEL_ID = "UCIpwajxKIeGiO679_1HudKQ"

def get_channel_stats():
    params = urllib.parse.urlencode({
        "part": "snippet,statistics",
        "id": CHANNEL_ID,
        "key": os.environ["YOUTUBE_API_KEY"]
    })
    url = "https://www.googleapis.com/youtube/v3/channels?" + params
    with urllib.request.urlopen(url, timeout=30) as response:
        data = json.load(response)
    return data["items"][0]["statistics"]

def generate_content(stats):
    brief = Path("content-brief.txt")
    topic = brief.read_text(encoding="utf-8") if brief.exists() else "UK Punjabi lifestyle and travel vlogs"

    prompt = f"""
    You are the YouTube AI assistant for Sahil Vlogger in UK.

    Channel statistics: {json.dumps(stats)}
    Content brief: {topic}

    Prepare today's content package:
    1. Five relevant video ideas.
    2. Three SEO-friendly YouTube titles.
    3. YouTube description.
    4. Relevant hashtags and tags.
    5. Thumbnail concept, 1280x720.
    6. Two community post drafts.
    7. Channel statistics summary.
    8. Practical channel growth suggestions.

    Use English and Punjabi where appropriate.
    Do not invent analytics or confirmed events.
    All content requires owner approval.
    """

    payload = {
        "model": "gpt-4.1-mini",
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }

    request = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=json.dumps(payload).encode(),
        headers={
            "Authorization": "Bearer " + os.environ["OPENAI_API_KEY"],
            "Content-Type": "application/json"
        }
    )

    with urllib.request.urlopen(request, timeout=120) as response:
        result = json.load(response)

    return result["choices"][0]["message"]["content"]

def send_email(content):
    sender = os.environ["GMAIL_ADDRESS"]
    recipient = os.environ["APPROVAL_EMAIL"]

    message = EmailMessage()
    message["From"] = sender
    message["To"] = recipient
    message["Subject"] = "Daily YouTube AI Agent - Approval Required"
    message.set_content(content)

    with smtplib.SMTP_SSL(
        "smtp.gmail.com", 465,
        context=ssl.create_default_context()
    ) as server:
        server.login(sender, os.environ["GMAIL_APP_PASSWORD"])
        server.send_message(message)

def main():
    today = datetime.now(ZoneInfo("Europe/London"))
    stats = get_channel_stats()
    content = generate_content(stats)

    report = (
        f"Sahil Vlogger in UK\n"
        f"Date: {today:%d %B %Y}\n\n"
        f"{content}\n\n"
        "FOR REVIEW ONLY. Nothing has been published."
    )

    send_email(report)
    print("Daily review email sent successfully.")

if __name__ == "__main__":
    main()
