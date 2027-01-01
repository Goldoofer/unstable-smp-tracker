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

    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    return {"uploads": [], "last_checked": None}


def get_videos(creator, channel_url):
    command = [
        "yt-dlp",
        "--flat-playlist",
        "--playlist-end", "10",
        "--dump-single-json",
        "--no-warnings",
        channel_url,
    ]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=True,
            timeout=120,
        )

        data = json.loads(result.stdout)
        videos = []

        for entry in data.get("entries", []):
            if not entry or not entry.get("id"):
                continue

            video_id = entry["id"]

            videos.append({
                "id": video_id,
                "creator": creator,
                "title": entry.get("title", "Untitled"),
                "upload_date": entry.get("upload_date"),
                "url": f"https://www.youtube.com/watch?v={video_id}",
            })

        return videos

    except Exception as error:
        print(f"Could not check {creator}: {error}")
        return []


def main():
    history = load_history()
    known_ids = {
        video["id"] for video in history.get("uploads", [])
    }

    new_uploads = []

    for creator, channel_url in CHANNELS.items():
        print(f"Checking {creator}...")

        videos = get_videos(creator, channel_url)

        for video in videos:
            if video["id"] not in known_ids:
                new_uploads.append(video)
                known_ids.add(video["id"])
                print(f"New upload: {video['title']}")

    history.setdefault("uploads", [])
    history["uploads"] = new_uploads + history["uploads"]
    history["last_checked"] = datetime.now(
        timezone.utc
    ).isoformat()

    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(history, file, indent=2)

    print(f"Finished! Found {len(new_uploads)} new uploads.")


if __name__ == "__main__":
    main()
