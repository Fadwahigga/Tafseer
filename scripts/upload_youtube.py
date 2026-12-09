#!/usr/bin/env python3
"""Upload one rendered episode to YouTube with the YouTube Data API (videos.insert).

Standard library only. Reads credentials from environment variables (GitHub secrets):
  YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN

Other environment variables:
  YOUTUBE_PRIVACY      private (default if unset) | unlisted | public. The workflow sets it.
  YOUTUBE_PLAYLIST_ID  if set, the uploaded video is added to this playlist. Needs a refresh
                       token with the youtube.force-ssl scope (upload alone is not enough).
  UPLOADED_FILE        the dedupe list, default state/uploaded.txt (the names workflow sets its own).
  YOUTUBE_TAGS         comma-separated tags, default "Quran,Tafsir".
  DRY_RUN              "1" to check everything and print the request without uploading

Usage:
  python scripts/upload_youtube.py out/episode_001.mp4 out/episode_001_metadata.txt 1

The metadata file is the one written by render.py: first line is the title, the
rest is the description. The third argument is the episode number, used to avoid
uploading the same episode twice (state/uploaded.txt).
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

TOKEN_URL = "https://oauth2.googleapis.com/token"
UPLOAD_URL = (
    "https://www.googleapis.com/upload/youtube/v3/videos"
    "?uploadType=resumable&part=snippet,status"
)
PLAYLIST_ITEMS_URL = "https://www.googleapis.com/youtube/v3/playlistItems?part=snippet"
UPLOADED_FILE = os.environ.get("UPLOADED_FILE", "state/uploaded.txt")  # the names playlist keeps its own list
CATEGORY_EDUCATION = "27"
VALID_PRIVACY = ("private", "unlisted", "public")


def fail(msg):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def already_uploaded(n):
    if not os.path.exists(UPLOADED_FILE):
        return False
    with open(UPLOADED_FILE) as f:
        return str(n) in {line.split()[0] for line in f if line.strip()}


def read_metadata(path):
    with open(path, encoding="utf-8") as f:
        lines = f.read().split("\n")
    title = lines[0].strip()
    description = "\n".join(lines[1:]).strip()
    if not title:
        fail("metadata file has an empty title")
    if len(title) > 100:
        title = title[:97] + "..."
    # YouTube rejects < and > in titles/descriptions, and descriptions over 5000 bytes.
    title = title.replace("<", "").replace(">", "")
    description = description.replace("<", "").replace(">", "")
    while len(description.encode("utf-8")) > 4900:
        description = description[:-50]
    return title, description


def access_token():
    for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"):
        if not os.environ.get(k):
            fail(f"missing secret/environment variable {k}")
    data = urllib.parse.urlencode({
        "client_id": os.environ["YT_CLIENT_ID"],
        "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"],
        "grant_type": "refresh_token",
    }).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(TOKEN_URL, data=data), timeout=60) as r:
            return json.load(r)["access_token"]
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")[:300]
        fail(f"token refresh failed ({e.code}): {body}. If this says invalid_grant, "
             "the refresh token expired or was revoked: create a new one (see docs).")


def add_to_playlist(token, playlist_id, vid):
    """Append the video to the playlist. Returns True on success, prints a warning otherwise."""
    body = {"snippet": {"playlistId": playlist_id,
                        "resourceId": {"kind": "youtube#video", "videoId": vid}}}
    req = urllib.request.Request(
        PLAYLIST_ITEMS_URL, data=json.dumps(body).encode("utf-8"), method="POST",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json; charset=UTF-8"},
    )
    try:
        with urllib.request.urlopen(req, timeout=60):
            return True
    except urllib.error.HTTPError as e:
        # Not fatal: the video is already uploaded and recorded, failing here would make the
        # next run upload it again. The warning shows in the Actions summary.
        print(f"::warning::uploaded, but could not add to playlist {playlist_id} ({e.code}): "
              f"{e.read().decode('utf-8', 'replace')[:300]}")
        return False


def main():
    if len(sys.argv) != 4:
        print(__doc__)
        return 2
    video, meta, episode = sys.argv[1], sys.argv[2], sys.argv[3]

    privacy = os.environ.get("YOUTUBE_PRIVACY", "private").strip().lower() or "private"
    if privacy not in VALID_PRIVACY:
        fail(f"YOUTUBE_PRIVACY must be one of {VALID_PRIVACY}, got {privacy!r}")
    if not os.path.exists(video):
        fail(f"video not found: {video}")
    if already_uploaded(episode):
        print(f"Episode {episode} is already listed in {UPLOADED_FILE}; skipping.")
        return 0

    title, description = read_metadata(meta)
    body = {
        "snippet": {
            "title": title,
            "description": description,
            "categoryId": CATEGORY_EDUCATION,
            "tags": [t.strip() for t in os.environ.get("YOUTUBE_TAGS", "Quran,Tafsir").split(",") if t.strip()],
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False,
        },
    }
    size = os.path.getsize(video)
    print(f"Episode {episode}: {title}")
    print(f"Privacy: {privacy}. File: {video} ({size} bytes)")
    if os.environ.get("DRY_RUN") == "1":
        print("DRY_RUN=1, not uploading. Request body:")
        print(json.dumps(body, ensure_ascii=False, indent=2))
        return 0

    token = access_token()
    init = urllib.request.Request(
        UPLOAD_URL,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json; charset=UTF-8",
            "X-Upload-Content-Length": str(size),
            "X-Upload-Content-Type": "video/mp4",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(init, timeout=60) as r:
            session = r.headers["Location"]
    except urllib.error.HTTPError as e:
        fail(f"could not start upload ({e.code}): {e.read().decode('utf-8', 'replace')[:500]}")

    with open(video, "rb") as f:
        data = f.read()
    put = urllib.request.Request(
        session, data=data, method="PUT",
        headers={"Content-Type": "video/mp4", "Content-Length": str(size)},
    )
    try:
        with urllib.request.urlopen(put, timeout=900) as r:
            result = json.load(r)
    except urllib.error.HTTPError as e:
        fail(f"upload failed ({e.code}): {e.read().decode('utf-8', 'replace')[:500]}")

    vid = result.get("id")
    if not vid:
        fail(f"upload response had no video id: {result}")
    os.makedirs(os.path.dirname(UPLOADED_FILE), exist_ok=True)
    with open(UPLOADED_FILE, "a") as f:
        f.write(f"{episode} {vid} {privacy}\n")
    print(f"Uploaded: https://www.youtube.com/watch?v={vid} (privacy: {privacy})")
    playlist = os.environ.get("YOUTUBE_PLAYLIST_ID", "").strip()
    if playlist and add_to_playlist(token, playlist, vid):
        print(f"Added to playlist https://www.youtube.com/playlist?list={playlist}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
