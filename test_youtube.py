import asyncio
from services.youtube import extract_video_id, fetch_metadata

TEST_URLS = [
    "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    "https://youtu.be/dQw4w9WgXcQ",
    "https://www.youtube.com/shorts/dQw4w9WgXcQ",
    "https://www.youtube.com/embed/dQw4w9WgXcQ",
    "https://m.youtube.com/watch?v=dQw4w9WgXcQ",
    "https://youtube.com/watch?v=abc",           # too short -> None
]


async def main():
    print("--- URL parsing ---")
    for u in TEST_URLS:
        print(f"{u} -> {extract_video_id(u)}")

    print("\n--- OEmbed metadata (valid) ---")
    meta = await fetch_metadata(TEST_URLS[0])
    print(meta)

    print("\n--- OEmbed metadata (non-existent ID) ---")
    meta_bad = await fetch_metadata("https://youtube.com/watch?v=aaaaaaaaaaa")
    print(meta_bad)   # should be None


if __name__ == "__main__":
    asyncio.run(main())