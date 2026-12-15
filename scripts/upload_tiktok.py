#!/usr/bin/env python3
"""Post one rendered episode to TikTok through Zernio (https://docs.zernio.com).

TikTok's own Content Posting API needs a person to confirm every post, so the channel posts
through Zernio, whose TikTok app is approved for scheduled publishing. Three calls:
POST /v1/media/presign, a PUT of the MP4 to the returned upload URL, then POST /v1/posts with
publishNow and tiktokSettings.

Standard library only. Reads the API key from the environment (GitHub secret):
  ZERNIO_API_KEY

Other environment variables:
  ZERNIO_ACCOUNT_ID  the Zernio id of the TikTok account; if unset, the one connected TikTok
                     account is looked up (and the run fails if there are none or several).
  UPLOADED_FILE      the dedupe list, default state/tiktok_uploaded.txt.
  EXTERNAL_ID_PREFIX the start of each post's externalId, default "tafseer-tiktok-episode-"
                     (tiktok_duas.yml sets "tafseer-tiktok-dua-", so dua N never matches episode N).
  DRY_RUN            "1" to check everything and print the request without posting.

Usage:
  python scripts/upload_tiktok.py out/episode_001.mp4 out/episode_001_metadata.txt 1

The metadata file is the one render.py writes: the first line is the title, the rest the
description. The caption is the two joined, cut to TikTok's 2,200 characters. Comments are
on, duets and stitches off; a toggle the creator turned off in the TikTok app is sent off.
The thumbnail render.py writes beside the video (<video stem>_thumb.jpg) becomes the cover
(video_cover_image_url), best-effort: without it TikTok picks a frame.
Accounts Zernio connects through TikTok's Business app publish videos as public only.

Never twice, never skipped. Every post carries the externalId EXTERNAL_ID_PREFIX + N
("tafseer-tiktok-episode-N", kept by Zernio for good) and the same Idempotency-Key. Before anything is uploaded, Zernio is
asked for this episode's posts on this account:
  - one TikTok published: it is recorded, nothing is posted again (a run that posted but died
    before its state was committed);
  - one still in progress (pending, processing, uploading): it is waited for, not posted again;
  - one failed: it is published again with POST /v1/posts/{id}/retry, not created again;
  - one removed from TikTok (cancelled): the run fails, a person decides;
  - none: a new post is created. A 409 "still processing" is waited for and a 409 duplicate
    content adopts the existing post.
The episode is recorded only once TikTok reports it published. A post still in progress
after WAIT_SEC is held: nothing is recorded, "held=true" goes to $GITHUB_OUTPUT, exit 0, and
the next run finds it by its externalId and waits again. One in progress for more than
STUCK_HOURS fails the run. Network errors and 5xx/429/408 answers are tried up to three
times; any other error fails the run with nothing recorded, so the next run retries.
"""
import datetime
import http.client
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://zernio.com/api/v1"
UPLOADED_FILE = os.environ.get("UPLOADED_FILE", "state/tiktok_uploaded.txt")
EXTERNAL_ID_PREFIX = os.environ.get("EXTERNAL_ID_PREFIX", "tafseer-tiktok-episode-")
CAPTION_MAX = 2200  # TikTok's caption limit
ATTEMPTS = 3
RETRY_WAIT_SEC = 30  # times the attempt number
TRANSIENT_CODES = (408, 429, 500, 502, 503, 504)
NETWORK_ERRORS = (urllib.error.URLError, OSError, http.client.HTTPException)
IN_PROGRESS = ("pending", "processing", "uploading")  # TikTok's "uploading" can last up to 48 hours
WAIT_SEC = 600      # how long one run waits for TikTok to finish
POLL_SEC = 30
STUCK_HOURS = 48    # in progress longer than this is reported, not waited for


def fail(msg):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def output(line):
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a") as f:
            f.write(line + "\n")


def already_uploaded(n):
    if not os.path.exists(UPLOADED_FILE):
        return False
    with open(UPLOADED_FILE) as f:
        return str(n) in {line.split()[0] for line in f if line.strip()}


def record(episode, post_id):
    os.makedirs(os.path.dirname(UPLOADED_FILE), exist_ok=True)
    with open(UPLOADED_FILE, "a") as f:
        f.write(f"{episode} {post_id}\n")


def caption(path):
    with open(path, encoding="utf-8") as f:
        lines = f.read().split("\n")
    title = lines[0].strip()
    if not title:
        fail("metadata file has an empty title")
    text = (title + "\n\n" + "\n".join(lines[1:]).strip()).strip()
    if len(text) > CAPTION_MAX:
        text = text[:CAPTION_MAX - 3].rstrip() + "..."
    return text


def read_json(raw):
    # strict=False: Zernio returns captions with raw newlines inside strings
    return json.loads(raw, strict=False) if raw else None


def transient(e):
    if isinstance(e, urllib.error.HTTPError):
        return e.code in TRANSIENT_CODES
    return isinstance(e, NETWORK_ERRORS)


def call(what, make_request, timeout=120, accept=()):
    """Send a request up to ATTEMPTS times; return (status, parsed body). An HTTP error whose code
    is in accept is returned like a success instead of failing the run."""
    for attempt in range(1, ATTEMPTS + 1):
        try:
            with urllib.request.urlopen(make_request(), timeout=timeout) as r:
                return r.status, read_json(r.read())
        except urllib.error.HTTPError as e:
            try:
                raw = e.read()
            except (OSError, http.client.HTTPException):
                raw = b""
            if e.code in accept:
                try:
                    return e.code, read_json(raw)
                except ValueError:
                    return e.code, None
            if not transient(e) or attempt == ATTEMPTS:
                fail(f"{what} failed ({e.code}): {raw.decode('utf-8', 'replace')[:500]}")
            print(f"::warning::{what}: {e.code}, trying again ({attempt}/{ATTEMPTS})")
        except NETWORK_ERRORS as e:
            if attempt == ATTEMPTS:
                fail(f"{what} failed: {e}")
            print(f"::warning::{what}: {e}, trying again ({attempt}/{ATTEMPTS})")
        time.sleep(RETRY_WAIT_SEC * attempt)


def api(key, method, path, body=None, headers=None, accept=()):
    def make():
        h = {"Authorization": f"Bearer {key}", **(headers or {})}
        data = None
        if body is not None:
            h["Content-Type"] = "application/json"
            data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        return urllib.request.Request(API + path, data=data, headers=h, method=method)
    return call(f"{method} {path.split('?')[0]}", make, accept=accept)


def tiktok_account(key):
    configured = os.environ.get("ZERNIO_ACCOUNT_ID", "").strip()
    if configured:
        return configured
    _, body = api(key, "GET", "/accounts?platform=tiktok&status=connected")
    accounts = (body or {}).get("accounts", [])
    if len(accounts) != 1:
        names = ", ".join(f"{a.get('username')} ({a.get('_id')})" for a in accounts) or "none"
        fail(f"expected one connected TikTok account in Zernio, found: {names}. "
             "Connect one, or set ZERNIO_ACCOUNT_ID")
    print(f"TikTok account: {accounts[0].get('username')} ({accounts[0]['_id']})")
    return accounts[0]["_id"]


def settings(key, account):
    """tiktokSettings for the post, checked against what the creator allows."""
    _, info = api(key, "GET", f"/accounts/{account}/tiktok/creator-info?mediaType=video")
    info = info or {}
    if not (info.get("creator") or {}).get("canPostMore", True):
        fail("TikTok says this account cannot post more right now (canPostMore is false)")
    levels = [p.get("value") for p in info.get("privacyLevels", [])]
    if "PUBLIC_TO_EVERYONE" not in levels:
        fail(f"public posting is not available for this account; TikTok allows {levels}")
    toggles = (info.get("postingLimits") or {}).get("interactionSettings") or {}

    def allowed(name, want):
        return want and (toggles.get(name) or {}).get("enabled", True)
    return {
        "privacy_level": "PUBLIC_TO_EVERYONE",
        "allow_comment": allowed("allow_comment", True),
        "allow_duet": allowed("allow_duet", False),
        "allow_stitch": allowed("allow_stitch", False),
        "content_preview_confirmed": True,
        "express_consent_given": True,
    }


def upload(key, path, content_type="video/mp4"):
    """Put a file on Zernio's storage and return its public URL."""
    size = os.path.getsize(path)
    _, presigned = api(key, "POST", "/media/presign",
                       {"filename": os.path.basename(path), "contentType": content_type, "size": size})
    with open(path, "rb") as f:
        data = f.read()
    call(f"upload of {os.path.basename(path)}", lambda: urllib.request.Request(
        presigned["uploadUrl"], data=data, method="PUT", headers={"Content-Type": content_type}),
        timeout=600)
    return presigned["publicUrl"]


def cover(key, video):
    """URL of the episode thumbnail render.py wrote beside the video, for the TikTok cover, or None.
    Best-effort like the YouTube thumbnail: a missing or failed cover never stops the post."""
    thumb = (video[:-4] if video.lower().endswith(".mp4") else video) + "_thumb.jpg"
    if not os.path.exists(thumb):
        print(f"::warning::no thumbnail at {thumb}; TikTok picks the cover frame")
        return None
    try:
        return upload(key, thumb, "image/jpeg")
    except SystemExit:  # fail() after the retries: post without the cover instead
        print("::warning::could not upload the thumbnail; TikTok picks the cover frame")
        return None


def leg(post, account):
    """This account's TikTok entry of a post ({} if it has none)."""
    for p in (post or {}).get("platforms", []):
        acc = p.get("accountId")
        acc = acc.get("_id") if isinstance(acc, dict) else acc
        if p.get("platform") == "tiktok" and acc in (None, account):
            return p
    return {}


def get_post(key, post_id):
    _, body = api(key, "GET", f"/posts/{post_id}")
    return (body or {}).get("post") or {}


def existing(key, account, ext):
    """The post Zernio already holds for this episode on this account, or None. With several
    (there should never be), a published one wins, then one in progress, then a failed one."""
    q = urllib.parse.urlencode({"externalId": ext, "platform": "tiktok", "accountId": account, "limit": 50})
    _, body = api(key, "GET", f"/posts?{q}")
    posts = [p for p in (body or {}).get("posts", []) if p.get("externalId") == ext and leg(p, account)]
    rank = {"published": 0, "pending": 1, "processing": 1, "uploading": 1, "failed": 2, "cancelled": 3}
    posts.sort(key=lambda p: rank.get(leg(p, account).get("status"), 4))
    if len(posts) > 1:
        print(f"::warning::Zernio holds {len(posts)} posts for {ext}: "
              + ", ".join(f"{p['_id']} {leg(p, account).get('status')}" for p in posts))
    return posts[0] if posts else None


def create(key, account, ext, text, url, tiktok):
    body = {
        "content": text,
        "mediaItems": [{"type": "video", "url": url}],
        "platforms": [{"platform": "tiktok", "accountId": account}],
        "tiktokSettings": tiktok,
        "publishNow": True,
        "externalId": ext,
    }
    for _ in range(ATTEMPTS):
        status, res = api(key, "POST", "/posts", body, headers={"Idempotency-Key": ext}, accept=(409,))
        res = res or {}
        if status != 409:
            return res.get("post") or {}  # 201 new, 200 a replay of this key, 207 TikTok refused
        dup = res.get("existingPostId") or (res.get("details") or {}).get("existingPostId")
        if dup:
            print(f"Zernio already has this content as post {dup}; using it")
            return get_post(key, dup)
        # idempotency_conflict: the first request with this key is still being processed
        print(f"Zernio is still processing an earlier request for {ext}; waiting")
        time.sleep(POLL_SEC)
    fail(f"Zernio kept answering 409 for {ext}: {res}")


def age_hours(post):
    try:
        created = datetime.datetime.fromisoformat(post["createdAt"].replace("Z", "+00:00"))
    except (KeyError, ValueError, AttributeError):
        return 0
    return (datetime.datetime.now(datetime.timezone.utc) - created).total_seconds() / 3600


def main():
    if len(sys.argv) != 4:
        print(__doc__)
        return 2
    video, meta, episode = sys.argv[1], sys.argv[2], sys.argv[3]
    if not os.path.exists(video):
        fail(f"video not found: {video}")
    if already_uploaded(episode):
        print(f"Episode {episode} is already listed in {UPLOADED_FILE}; skipping.")
        return 0

    text = caption(meta)
    ext = f"{EXTERNAL_ID_PREFIX}{episode}"
    print(f"Episode {episode}: {text.splitlines()[0]}")
    print(f"File: {video} ({os.path.getsize(video)} bytes). Caption: {len(text)} characters")
    if os.environ.get("DRY_RUN") == "1":
        print("DRY_RUN=1, not posting. Caption:")
        print(text)
        return 0

    key = os.environ.get("ZERNIO_API_KEY", "").strip()
    if not key:
        fail("ZERNIO_API_KEY is not set")
    account = tiktok_account(key)

    post = existing(key, account, ext)
    if post:
        state = leg(post, account).get("status")
        print(f"Zernio already has post {post['_id']} for this episode (TikTok {state}); not posting again")
        if state == "cancelled":
            fail(f"post {post['_id']} for episode {episode} was removed from TikTok. Post it again by "
                 f"hand, or delete that post in Zernio so the next run posts it, or add "
                 f"'{episode} {post['_id']}' to {UPLOADED_FILE} to skip it")
        if state == "failed":
            print(f"It failed ({leg(post, account).get('errorMessage')}); publishing it again")
            _, res = api(key, "POST", f"/posts/{post['_id']}/retry",
                         {"platforms": [{"platform": "tiktok", "accountId": account}]})
            post = (res or {}).get("post") or get_post(key, post["_id"])
    else:
        tiktok = settings(key, account)
        image = cover(key, video)
        if image:
            tiktok["video_cover_image_url"] = image
        post = create(key, account, ext, text, upload(key, video), tiktok)
    post_id = post.get("_id")
    if not post_id:
        fail(f"Zernio returned no post id: {post}")

    # Record only what TikTok reports published; wait a while for one still in progress
    deadline = time.time() + WAIT_SEC
    while True:
        tl = leg(post, account)
        state = tl.get("status")
        if state == "published":
            record(episode, post_id)
            print(f"Posted to TikTok: Zernio post {post_id}"
                  + (f", {tl['platformPostUrl']}" if tl.get("platformPostUrl") else ""))
            return 0
        if state not in IN_PROGRESS:
            fail(f"TikTok did not take post {post_id} (TikTok {state}): {tl.get('errorMessage') or post}. "
                 "The next run publishes the same post again")
        if age_hours(post) > STUCK_HOURS:
            fail(f"post {post_id} has been '{state}' on TikTok for over {STUCK_HOURS} hours; check it in Zernio")
        if time.time() >= deadline:
            print(f"::warning::TikTok is still processing post {post_id} ({state}); not recorded yet. "
                  "The next run finds it and records it once published.")
            output("held=true")
            return 0
        time.sleep(POLL_SEC)
        post = get_post(key, post_id)


if __name__ == "__main__":
    sys.exit(main())
