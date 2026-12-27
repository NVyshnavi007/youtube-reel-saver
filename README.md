# YouTube Reel Saver

Save YouTube videos → auto-categorized → timestamped summaries → weekly digest.

> "Millionaires don't save for dreams — they save what compounds."

## Status
Step 1 — in progress.

## Success Signal
20 users save 3+ videos each in 2 weeks, and 5+ open a summary.

## Why YouTube, not Instagram
Instagram Reels was the original target. Ruled out because: Graph API only
exposes professional-account media; no transcript API; scraping violates
Meta ToS. YouTube was chosen because Data API + OEmbed + captions make the
core features buildable without violating terms.

## Tech Stack
Python · FastAPI · SQLite · OEmbed · youtube-transcript-api · LLM · Render