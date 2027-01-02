from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

from db import (
    init_db,
    save_reel,
    list_reels,
    delete_reel,
    update_category,
    update_summary,
)
from services.youtube import fetch_metadata
from services.summarizer import get_transcript, summarize, categorize

app = FastAPI(title="YouTube Reel Saver")
init_db()

STATIC_DIR = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class SaveRequest(BaseModel):
    url: str


class CategoryRequest(BaseModel):
    category: str


@app.get("/")
def root():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/save")
async def save(req: SaveRequest):
    meta = await fetch_metadata(req.url)
    if meta is None:
        raise HTTPException(
            status_code=400, detail="Invalid or unavailable YouTube URL"
        )

    row = save_reel(meta)
    if row is None:
        raise HTTPException(status_code=409, detail="Video already saved")

    transcript = get_transcript(meta["video_id"])
    if transcript:
        cat = categorize(transcript)
        summ = summarize(transcript)
        update_category(row["id"], cat)
        update_summary(row["id"], summ)
        row["category"] = cat
        row["summary"] = summ

    return row


@app.get("/reels")
def reels():
    return list_reels()


@app.delete("/reels/{reel_id}")
def delete(reel_id: int):
    ok = delete_reel(reel_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Reel not found")
    return {"deleted": True}


@app.patch("/reels/{reel_id}/category")
def set_category(reel_id: int, req: CategoryRequest):
    ok = update_category(reel_id, req.category)
    if not ok:
        raise HTTPException(status_code=404, detail="Reel not found")
    return {"updated": True}