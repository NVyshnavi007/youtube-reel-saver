from db import init_db, save_reel, list_reels, delete_reel, update_category

SAMPLE = {
    "video_id": "dQw4w9WgXcQ",
    "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    "title": "Test Video",
    "channel": "Test Channel",
    "thumbnail_url": "https://i.ytimg.com/vi/dQw4w9WgXcQ/hqdefault.jpg",
}

init_db()
print("init: ok")

saved = save_reel(SAMPLE)
print("saved:", saved is not None)

dup = save_reel(SAMPLE)
print("duplicate rejected:", dup is None)

reels = list_reels()
print("list count:", len(reels))

ok = update_category(reels[0]["id"], "AI Tools")
print("category updated:", ok)

after = list_reels()[0]
print("new category:", after["category"])

deleted = delete_reel(reels[0]["id"])
print("deleted:", deleted)

print("list after delete:", len(list_reels()))