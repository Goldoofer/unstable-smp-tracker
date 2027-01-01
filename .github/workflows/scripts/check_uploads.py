
import json
import os
import subprocess
from datetime import datetime, timezone

CHANNELS = {
    "Parrot": "https://www.youtube.com/@ParrotX2/videos",
    "Spoke": "https://www.youtube.com/@Spokeishere/videos",
    "Wemmbu": "https://www.youtube.com/@wemmbumc/videos",
    "FlameFrags": "https://www.youtube.com/@FlameFragsMC/videos",
}

DATA_FILE = "data/uploads.json"


def load_history():
    os.makedirs("data", exist_ok=True)

    if not os.path.exists(DATA_FILE):
        return {"last_checked": None, "uploads": []}

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def get_videos(creator, channel_url):
    command = [
        "yt-dlp",
        "--flat-playlist",
        "--playlist-end", "10",
        "--dump-single-json",
        "--no-warnings",
        channel_url
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        timeout=180
    )

    if result.returncode != 0:
        print(f"Could not check {creator}: {result.stderr[-300:]}")
        return []

    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError:
        print(f"Invalid response for {creator}")
        return []

    videos = []

    for entry in data.get("entries", []):
        if not entry:
            continue

        video_id = entry.get("id")
        if not video_id:
            continue

        videos.append({
            "id": video_id,
            "creator": creator,
            "title": entry.get("title", "Untitled video"),
            "upload_date": entry.get("upload_date", "Unknown"),
            "url": f"https://www.youtube.com/watch?v={video_id}"
        })

    return videos


def main():
    history = load_history()
    known_ids = {
        video.get("id")
        for video in history.get("uploads", [])
    }

    new_uploads = []

    for creator, channel_url in CHANNELS.items():
        print(f"Checking {creator}...")

        for video in get_videos(creator, channel_url):
            if video["id"] not in known_ids:
                print(f"NEW VIDEO: {creator} - {video['title']}")
                new_uploads.append(video)
                known_ids.add(video["id"])

    history["uploads"] = (
        new_uploads + history.get("uploads", [])
    )[:200]

    history["last_checked"] = datetime.now(
        timezone.utc
    ).isoformat()

    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(history, file, indent=2, ensure_ascii=False)

    print(f"Check complete. {len(new_uploads)} new uploads found.")


if __name__ == "__main__":
    main()
