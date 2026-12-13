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
  DRY_RUN            "1" to check everything and print the request without posting.

Usage:
  python scripts/upload_tiktok.py out/episode_001.mp4 out/episode_001_metadata.txt 1

The metadata file is the one render.py writes: the first line is the title, the rest the
description. The caption is the two joined, cut to TikTok's 2,200 characters. Comments are
on, duets and stitches off; a toggle the creator turned off in the TikTok app is sent off.
Accounts Zernio connects through TikTok's Business app publish videos as public only.

Duplicates: the episode is skipped if it is already in the dedupe list, and the post is
created with the Idempotency-Key "tafseer-tiktok-episode-N", so a retry, or a run that posted
but died before the list was committed, gets the original post back instead of a second one
(Zernio keeps keys for 24 hours; it also refuses the same content posted twice within 24 hours).
A replayed post that TikTok had refused is published again with POST /v1/posts/{id}/retry.
Network errors and 5xx/429/408 answers are tried up to three times; anything else fails at
once and nothing is recorded, so the next run retries the episode.
"""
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
CAPTION_MAX = 2200  # TikTok's caption limit
ATTEMPTS = 3
RETRY_WAIT_SEC = 30  # times the attempt number
TRANSIENT_CODES = (408, 429, 500, 502, 503, 504)
NETWORK_ERRORS = (urllib.error.URLError, OSError, http.client.HTTPException)
# Platform statuses that mean TikTok has the post; "uploading" can last hours and settles on its own
ACCEPTED = ("published", "uploading", "processing", "pending")


def fail(msg):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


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


def error_body(e):
    try:
        return e.read().decode("utf-8", "replace")[:500]
    except (OSError, http.client.HTTPException):
        return ""


def transient(e):
    if isinstance(e, urllib.error.HTTPError):
        return e.code in TRANSIENT_CODES
    return isinstance(e, NETWORK_ERRORS)


def call(what, make_request, timeout=120):
    """Send a request up to ATTEMPTS times; return (status, parsed JSON body or None)."""
    for attempt in range(1, ATTEMPTS + 1):
        try:
            with urllib.request.urlopen(make_request(), timeout=timeout) as r:
                raw = r.read()
                return r.status, (json.loads(raw) if raw else None)
        except urllib.error.HTTPError as e:
            if not transient(e) or attempt == ATTEMPTS:
                fail(f"{what} failed ({e.code}): {error_body(e)}")
            print(f"::warning::{what}: {e.code}, trying again ({attempt}/{ATTEMPTS})")
        except NETWORK_ERRORS as e:
            if attempt == ATTEMPTS:
                fail(f"{what} failed: {e}")
            print(f"::warning::{what}: {e}, trying again ({attempt}/{ATTEMPTS})")
        time.sleep(RETRY_WAIT_SEC * attempt)


def api(key, method, path, body=None, headers=None):
    def make():
        h = {"Authorization": f"Bearer {key}", **(headers or {})}
        data = None
        if body is not None:
            h["Content-Type"] = "application/json"
            data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        return urllib.request.Request(API + path, data=data, headers=h, method=method)
    return call(f"{method} {path.split('?')[0]}", make)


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


def upload(key, video):
    """Put the MP4 on Zernio's storage and return its public URL."""
    size = os.path.getsize(video)
    _, presigned = api(key, "POST", "/media/presign",
                       {"filename": os.path.basename(video), "contentType": "video/mp4", "size": size})
    with open(video, "rb") as f:
        data = f.read()
    call("upload of the video", lambda: urllib.request.Request(
        presigned["uploadUrl"], data=data, method="PUT", headers={"Content-Type": "video/mp4"}),
        timeout=600)
    return presigned["publicUrl"]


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
    tiktok = settings(key, account)
    url = upload(key, video)
    status, body = api(key, "POST", "/posts", {
        "content": text,
        "mediaItems": [{"type": "video", "url": url}],
        "platforms": [{"platform": "tiktok", "accountId": account}],
        "tiktokSettings": tiktok,
        "publishNow": True,
    }, headers={"Idempotency-Key": f"tafseer-tiktok-episode-{episode}"})

    # 207 is a 2xx: Zernio created the post but TikTok refused it, so branch on the statuses
    post = (body or {}).get("post") or {}
    leg = next((p for p in post.get("platforms", []) if p.get("platform") == "tiktok"), {})
    if status == 200 and leg.get("status") == "failed" and post.get("_id"):
        # 200 is a replay of this episode's key: an earlier run's post that TikTok refused.
        # Creating it again would only replay it, so publish that post again instead.
        print(f"An earlier run's post {post['_id']} failed ({leg.get('errorMessage')}); retrying it")
        status, body = api(key, "POST", f"/posts/{post['_id']}/retry",
                           {"platforms": [{"platform": "tiktok", "accountId": account}]})
        post = (body or {}).get("post") or {}
        leg = next((p for p in post.get("platforms", []) if p.get("platform") == "tiktok"), {})
    if status == 207 or post.get("status") == "failed" or leg.get("status") not in ACCEPTED:
        fail(f"TikTok did not take the post ({status}, post {post.get('status')}, "
             f"tiktok {leg.get('status')}): {leg.get('errorMessage') or body}")
    post_id = post.get("_id")
    if not post_id:
        fail(f"post response had no id: {body}")
    record(episode, post_id)
    print(f"Posted to TikTok: Zernio post {post_id}, TikTok status {leg.get('status')}"
          + (f", {leg['platformPostUrl']}" if leg.get("platformPostUrl") else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
