import os
import httpx
from youtube_transcript_api import YouTubeTranscriptApi

LLM_API_KEY = os.getenv("LLM_API_KEY", "")

CATEGORIES = [
    "Projects",
    "Business Ideas",
    "AI Tools",
    "Knowledge",
    "Financial Advice",
    "Personality Development",
]


def get_transcript(video_id: str) -> list[dict] | None:
    """Return timed transcript segments, or None if unavailable."""
    try:
        api = YouTubeTranscriptApi()
        fetched = api.fetch(video_id, languages=["en"])
        return [
            {"text": seg.text, "start": round(seg.start, 1)}
            for seg in fetched
        ]
    except Exception:
        return None


def _call_llm(prompt: str) -> str | None:
    """Call Groq free-tier LLM."""
    if not LLM_API_KEY:
        return None
    try:
        resp = httpx.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {LLM_API_KEY}"},
            json={
                "model": "llama-3.1-8b-instant",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.2,
            },
            timeout=30,
        )
        if resp.status_code != 200:
            return None
        return resp.json()["choices"][0]["message"]["content"].strip()
    except Exception:
        return None


def summarize(transcript: list[dict]) -> str:
    """Timestamped summary from transcript segments."""
    text = "\n".join(f"[{int(s['start'])}s] {s['text']}" for s in transcript)
    prompt = (
        "You are summarizing a YouTube video transcript. "
        "Write 3-5 short bullet points. Each bullet must start with the timestamp "
        "of the transcript segment it comes from, like '04:20 — the point'. "
        "Do not invent content. If the transcript is unclear, say so.\n\n"
        f"Transcript:\n{text[:6000]}"
    )
    out = _call_llm(prompt)
    if not out:
        return "Summary unavailable."
    return out


def categorize(transcript: list[dict]) -> str:
    """Classify into exactly one category; fall back to Uncategorized."""
    text = " ".join(s["text"] for s in transcript)[:4000]
    prompt = (
        "Classify this YouTube video transcript into exactly one of these categories: "
        + ", ".join(CATEGORIES)
        + ", Uncategorized. Return only the category name.\n\n"
        + text
    )
    out = _call_llm(prompt)
    if not out:
        return "Uncategorized"
    for c in CATEGORIES:
        if c.lower() in out.lower():
            return c
    return "Uncategorized"