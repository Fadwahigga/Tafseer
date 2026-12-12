#!/usr/bin/env python3
"""Upload one rendered episode to YouTube with the YouTube Data API (videos.insert).

Standard library only. Reads credentials from environment variables (GitHub secrets):
  YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN

Other environment variables:
  YOUTUBE_PRIVACY      private (default if unset) | unlisted | public. The workflow sets it.
  YOUTUBE_PLAYLIST_ID  if set, the uploaded video is added to this playlist. Needs a refresh
                       token with the youtube.force-ssl scope (upload alone is not enough).
  UPLOADED_FILE        the dedupe list, default state/uploaded.txt (every other workflow sets its own).
  YOUTUBE_TAGS         comma-separated tags, default "Quran,Tafsir"; per-episode tags from
                       <video stem>_tags.txt (written by render.py) are added to them.
  YOUTUBE_CHANNEL_URL  channel link for the description footer, default the channel's handle URL.
  DRY_RUN              "1" to check everything and print the request without uploading

Usage:
  python scripts/upload_youtube.py out/episode_001.mp4 out/episode_001_metadata.txt 1

The metadata file is the one written by render.py: first line is the title, the
rest is the description. The third argument is the episode number, used to avoid
uploading the same episode twice (state/uploaded.txt).

Sidecars written by render.py next to the video are applied after a successful upload,
each best-effort (a failure prints a warning and never fails the run, because the video
is already uploaded and recorded): <video>_thumb.jpg becomes the custom thumbnail
(needs a phone-verified channel) and <video stem>.ar.srt / .en.srt become caption tracks
(needs the youtube.force-ssl scope, the same one the playlist step needs).

The upload itself is tried up to three times on network errors and YouTube 5xx/429/408
answers, using the resumable protocol's status query between attempts so a video that did
arrive is never sent twice. Auth, quota and bad-request errors fail at once. If all attempts
fail, nothing is written to the dedupe list and the next scheduled run retries the episode.

One refusal is not a failure: "uploadLimitExceeded" (the channel's own upload limit, which moves
from day to day) prints a warning, writes refused=true to $GITHUB_OUTPUT and exits 0. Nothing was
uploaded or recorded; the workflow then keeps its pointer, opens no issue and records a pause
that scheduler.yml honours.

Before uploading, the channel's 100 newest uploads are checked for a video with the same
title. That covers the case where an earlier run uploaded the video but died before the dedupe
list was committed: the video is recorded and not uploaded again. To re-upload an episode on
purpose, delete or rename the old video first.
"""
import http.client
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

TOKEN_URL = "https://oauth2.googleapis.com/token"
UPLOAD_URL = (
    "https://www.googleapis.com/upload/youtube/v3/videos"
    "?uploadType=resumable&part=snippet,status"
)
PLAYLIST_ITEMS_URL = "https://www.googleapis.com/youtube/v3/playlistItems?part=snippet"
THUMBNAIL_URL = "https://www.googleapis.com/upload/youtube/v3/thumbnails/set?uploadType=media&videoId="
CAPTIONS_URL = "https://www.googleapis.com/upload/youtube/v3/captions?uploadType=multipart&part=snippet"
CAPTION_NAMES = {"ar": "العربية", "en": "English"}
CHANNEL_URL = os.environ.get("YOUTUBE_CHANNEL_URL", "https://www.youtube.com/@TheLightMisbah").strip()
UPLOADED_FILE = os.environ.get("UPLOADED_FILE", "state/uploaded.txt")  # the names playlist keeps its own list
CATEGORY_EDUCATION = "27"
VALID_PRIVACY = ("private", "unlisted", "public")
CHANNELS_URL = "https://www.googleapis.com/youtube/v3/channels?part=contentDetails&mine=true"
UPLOADS_LIST_URL = "https://www.googleapis.com/youtube/v3/playlistItems?part=snippet&maxResults=50&playlistId="
UPLOAD_ATTEMPTS = 3
RETRY_WAIT_SEC = 30  # times the attempt number
TRANSIENT_CODES = (308, 408, 429, 500, 502, 503, 504)  # 308 = Resume Incomplete: ask the session, then resume


def fail(msg):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def limit_reached():
    """YouTube refused the upload for the channel's upload limit: nothing arrived, nothing is
    recorded. Exit 0 with refused=true so the workflow pauses the schedule instead of failing."""
    print("::warning::YouTube refused the upload: the channel's upload limit is reached "
          "(uploadLimitExceeded). Nothing was uploaded; the item is retried after the pause.")
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a") as f:
            f.write("refused=true\n")
    sys.exit(0)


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


def previous_video_id(episode):
    """Video id of the highest-numbered episode below this one in the uploaded list, or None."""
    if not os.path.exists(UPLOADED_FILE):
        return None
    best = None
    with open(UPLOADED_FILE) as f:
        for line in f:
            parts = line.split()
            if len(parts) >= 2 and parts[0].isdigit() and int(parts[0]) < int(episode):
                if best is None or int(parts[0]) > best[0]:
                    best = (int(parts[0]), parts[1])
    return best[1] if best else None


def footer(episode, playlist):
    """Bilingual links appended to every description: channel, playlist, previous episode."""
    lines = [f"القناة | Channel: {CHANNEL_URL}"] if CHANNEL_URL else []
    if playlist:
        lines.append(f"قائمة التشغيل | Playlist: https://www.youtube.com/playlist?list={playlist}")
    prev = previous_video_id(episode)
    if prev:
        lines.append(f"الحلقة السابقة | Previous episode: https://www.youtube.com/watch?v={prev}")
    return "\n".join(lines)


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


# What a dropped or garbled connection can raise. http.client's IncompleteRead and BadStatusLine
# are not OSErrors, so they are named separately.
NETWORK_ERRORS = (urllib.error.URLError, OSError, http.client.HTTPException)


def transient(e):
    """Network trouble or a YouTube-side error, worth another attempt. Auth, quota and bad
    request errors are not: they come back the same every time."""
    if isinstance(e, urllib.error.HTTPError):
        return e.code in TRANSIENT_CODES
    return isinstance(e, NETWORK_ERRORS)


def start_session(token, body, size):
    """Open a resumable upload session and return its URI."""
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
    with urllib.request.urlopen(init, timeout=60) as r:
        return r.headers["Location"]


def send(session, data, offset):
    """PUT the video bytes from `offset` to the session; returns the finished video resource."""
    size = len(data)
    headers = {"Content-Type": "video/mp4", "Content-Length": str(size - offset)}
    if offset:
        headers["Content-Range"] = f"bytes {offset}-{size - 1}/{size}"
    req = urllib.request.Request(session, data=data[offset:], method="PUT", headers=headers)
    with urllib.request.urlopen(req, timeout=900) as r:
        return json.load(r)


def session_status(session, size):
    """Ask the session what it holds, the resumable protocol's status query. Returns
    ("done", video resource) when the upload already completed, ("partial", offset) when
    `offset` bytes arrived, ("gone", None) when YouTube says the session no longer exists (404 or
    410), and ("unknown", None) when the query itself failed. Unknown is not gone: the upload may
    have finished, so starting a new session then would send the video a second time."""
    req = urllib.request.Request(
        session, data=b"", method="PUT",
        headers={"Content-Type": "video/mp4", "Content-Length": "0", "Content-Range": f"bytes */{size}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return "done", json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 308:  # Resume Incomplete; Range is "bytes=0-N", absent when nothing arrived
            rng = e.headers.get("Range")
            return "partial", (int(rng.split("-")[-1]) + 1) if rng else 0
        return ("gone", None) if e.code in (404, 410) else ("unknown", None)
    except NETWORK_ERRORS:
        return "unknown", None


def upload_video(token, body, video, size):
    """The resumable upload, up to UPLOAD_ATTEMPTS tries. After a failed send the session is asked
    what it received, so a video that did arrive is never sent twice (a duplicate on the channel is
    worse than a lost slot) and a partial one continues from where it stopped. Errors that would
    repeat (auth, quota, bad request) fail at once, as before."""
    with open(video, "rb") as f:
        data = f.read()
    session, offset, unsure = None, 0, False
    for attempt in range(1, UPLOAD_ATTEMPTS + 1):
        try:
            if unsure:  # the last status query failed: ask again before sending anything
                state, info = session_status(session, size)
                if state == "unknown":
                    raise OSError("could not ask the upload session what it holds")
                unsure = False
                if state == "done":
                    return info
                if state == "partial":
                    offset = info
                else:
                    session = None
            if session is None:
                session, offset = start_session(token, body, size), 0
            return send(session, data, offset)
        except NETWORK_ERRORS as e:  # HTTPError is a URLError
            if not transient(e):
                detail = e.read().decode("utf-8", "replace")[:500] if isinstance(e, urllib.error.HTTPError) else str(e)
                if "uploadLimitExceeded" in detail:
                    limit_reached()
                fail(f"upload failed ({getattr(e, 'code', type(e).__name__)}): {detail}")
            print(f"::warning::upload attempt {attempt} of {UPLOAD_ATTEMPTS} failed: {e}")
            if session is not None:
                state, info = session_status(session, size)
                if state == "done":
                    return info
                if state == "partial":
                    offset = info
                elif state == "gone":
                    session = None
                else:
                    unsure = True
            if attempt < UPLOAD_ATTEMPTS:
                time.sleep(RETRY_WAIT_SEC * attempt)
    fail(f"upload failed after {UPLOAD_ATTEMPTS} attempts; nothing was recorded, the next run retries this "
         "episode (its title check finds the video if it did arrive)")


def api_get(token, url):
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def already_on_channel(token, title):
    """Video id of a video with exactly this title among the channel's 100 newest uploads, or
    None. The dedupe list misses a video when a run died after the upload and before the list
    was committed (a rejected push, a killed runner); this catches that before a second upload.
    Costs 2 or 3 quota units. Best-effort: on any error it returns None and the upload goes
    ahead, which is no worse than before this check existed."""
    try:
        uploads = api_get(token, CHANNELS_URL)["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
        page = ""
        for _ in range(2):
            d = api_get(token, UPLOADS_LIST_URL + uploads + (f"&pageToken={page}" if page else ""))
            for item in d.get("items", []):
                if item["snippet"]["title"] == title:
                    return item["snippet"]["resourceId"]["videoId"]
            page = d.get("nextPageToken")
            if not page:
                break
    except (*NETWORK_ERRORS, KeyError, IndexError, ValueError) as e:
        print(f"::warning::could not check the channel for an earlier upload of this title: {e}")
    return None


def record(episode, vid, privacy):
    """Append the episode to the dedupe list. Done before the best-effort extras so a failure
    there can never cause a second upload."""
    os.makedirs(os.path.dirname(UPLOADED_FILE), exist_ok=True)
    with open(UPLOADED_FILE, "a") as f:
        f.write(f"{episode} {vid} {privacy}\n")


def error_body(e):
    """The first 300 characters of an HTTPError's body, for a warning after record(). Reading it is
    network I/O too; a timeout here must not fail the run any more than the request itself."""
    try:
        return e.read().decode("utf-8", "replace")[:300]
    except (OSError, http.client.HTTPException):
        return ""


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
              f"{error_body(e)}")
        return False
    except NETWORK_ERRORS as e:
        print(f"::warning::uploaded, but could not add to playlist {playlist_id}: {e}")
        return False


def sidecars(video):
    """Thumbnail and caption files render.py wrote beside the video, if present."""
    stem = video[:-4] if video.lower().endswith(".mp4") else video
    thumb = stem + "_thumb.jpg"
    caps = [(lang, stem + f".{lang}.srt") for lang in ("ar", "en") if os.path.exists(stem + f".{lang}.srt")]
    return (thumb if os.path.exists(thumb) else None), caps


def tags_for(video):
    """YOUTUBE_TAGS plus the per-episode tags render.py wrote to <stem>_tags.txt, if any,
    deduplicated and kept under YouTube's 500-character total."""
    tags = [t.strip() for t in os.environ.get("YOUTUBE_TAGS", "Quran,Tafsir").split(",") if t.strip()]
    stem = video[:-4] if video.lower().endswith(".mp4") else video
    path = stem + "_tags.txt"
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            tags += [t.strip() for t in f.read().split(",") if t.strip()]
    out, total = [], 0
    for t in dict.fromkeys(tags):
        if total + len(t) + 2 > 480:
            break
        out.append(t)
        total += len(t) + 2
    return out


def set_thumbnail(token, vid, path):
    """Set the custom thumbnail. Best-effort: warns and returns False on any API error."""
    with open(path, "rb") as f:
        data = f.read()
    req = urllib.request.Request(
        THUMBNAIL_URL + urllib.parse.quote(vid), data=data, method="POST",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "image/jpeg",
                 "Content-Length": str(len(data))},
    )
    try:
        with urllib.request.urlopen(req, timeout=120):
            return True
    except urllib.error.HTTPError as e:
        print(f"::warning::uploaded, but could not set the thumbnail ({e.code}): "
              f"{error_body(e)}")
        return False
    except NETWORK_ERRORS as e:
        print(f"::warning::uploaded, but could not set the thumbnail: {e}")
        return False


def add_caption(token, vid, lang, path):
    """Upload one .srt as a published caption track. Best-effort, like set_thumbnail."""
    with open(path, "rb") as f:
        srt = f.read()
    boundary = "tafseer_caption_boundary"
    snippet = json.dumps({"snippet": {"videoId": vid, "language": lang,
                                      "name": CAPTION_NAMES.get(lang, lang), "isDraft": False}},
                         ensure_ascii=False).encode("utf-8")
    body = (f"--{boundary}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n".encode() + snippet
            + f"\r\n--{boundary}\r\nContent-Type: application/octet-stream\r\n\r\n".encode() + srt
            + f"\r\n--{boundary}--\r\n".encode())
    req = urllib.request.Request(
        CAPTIONS_URL, data=body, method="POST",
        headers={"Authorization": f"Bearer {token}",
                 "Content-Type": f"multipart/related; boundary={boundary}",
                 "Content-Length": str(len(body))},
    )
    try:
        with urllib.request.urlopen(req, timeout=120):
            return True
    except urllib.error.HTTPError as e:
        print(f"::warning::uploaded, but could not add the {lang} captions ({e.code}): "
              f"{error_body(e)}")
        return False
    except NETWORK_ERRORS as e:
        print(f"::warning::uploaded, but could not add the {lang} captions: {e}")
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
    playlist = os.environ.get("YOUTUBE_PLAYLIST_ID", "").strip()
    extra = footer(episode, playlist)
    if extra:
        description = (description + "\n\n" + extra).strip()
        while len(description.encode("utf-8")) > 4900:  # the same cap read_metadata applies
            description = description[:-50]
    body = {
        "snippet": {
            "title": title,
            "description": description,
            "categoryId": CATEGORY_EDUCATION,
            "tags": tags_for(video),
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False,
        },
    }
    size = os.path.getsize(video)
    thumb, caps = sidecars(video)
    print(f"Episode {episode}: {title}")
    print(f"Privacy: {privacy}. File: {video} ({size} bytes)")
    print(f"Thumbnail: {thumb or 'none'}. Captions: {', '.join(f'{l} {p}' for l, p in caps) or 'none'}")
    if os.environ.get("DRY_RUN") == "1":
        print("DRY_RUN=1, not uploading. Request body:")
        print(json.dumps(body, ensure_ascii=False, indent=2))
        return 0

    token = access_token()
    earlier = already_on_channel(token, title)
    if earlier:
        record(episode, earlier, privacy)
        print(f"Episode {episode} is already on the channel as https://www.youtube.com/watch?v={earlier} "
              "(same title); recorded it, not uploading again.")
        return 0
    result = upload_video(token, body, video, size)

    vid = result.get("id")
    if not vid:
        fail(f"upload response had no video id: {result}")
    record(episode, vid, privacy)
    print(f"Uploaded: https://www.youtube.com/watch?v={vid} (privacy: {privacy})")
    if thumb and set_thumbnail(token, vid, thumb):
        print("Thumbnail set.")
    for lang, path in caps:
        if add_caption(token, vid, lang, path):
            print(f"Captions added: {lang}")
    if playlist and add_to_playlist(token, playlist, vid):
        print(f"Added to playlist https://www.youtube.com/playlist?list={playlist}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
