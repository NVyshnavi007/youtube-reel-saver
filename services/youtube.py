import re
import httpx

URL_PATTERNS = [
    r"(?:youtube\.com/watch\?v=)([A-Za-z0-9_-]{11})",
    r"(?:youtu\.be/)([A-Za-z0-9_-]{11})",
    r"(?:youtube\.com/shorts/)([A-Za-z0-9_-]{11})",
    r"(?:youtube\.com/embed/)([A-Za-z0-9_-]{11})",
]


def extract_video_id(url: str) -> str | None:
    """Extract the 11-char video ID from any YouTube URL format."""
    for pattern in URL_PATTERNS:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


async def fetch_metadata(url: str) -> dict | None:
    """Fetch title, channel, thumbnail via OEmbed (no API key needed)."""
    video_id = extract_video_id(url)
    if not video_id:
        return None

    oembed_url = "https://www.youtube.com/oembed"
    params = {"url": f"https://www.youtube.com/watch?v={video_id}", "format": "json"}

    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(oembed_url, params=params)
        if resp.status_code != 200:
            return None
        data = resp.json()

    return {
        "video_id": video_id,
        "url": f"https://www.youtube.com/watch?v={video_id}",
        "title": data.get("title"),
        "channel": data.get("author_name"),
        "thumbnail_url": data.get("thumbnail_url"),
    }