#!/usr/bin/env python3
"""Compare every playlist's uploaded list in state/ with what is on the channel.

Run weekly by .github/workflows/youtube_check.yml. Reads only, never changes the channel.
Same credentials as the uploader: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN.

The playlists are read from the workflows themselves (YOUTUBE_PLAYLIST_ID and UPLOADED_FILE in
each .github/workflows/*.yml, the uploaded list defaulting to state/uploaded.txt as in the
uploader), so there is no second copy of the ids to drift. For each one it reports:
  - a malformed line, or a key or video id listed twice, in the uploaded list
  - a recorded video that is gone from YouTube, not processed (failed, rejected, deleted), or
    whose privacy differs from the one recorded
  - a recorded video missing from its playlist (the uploader's playlist step only warns)
  - a playlist video listed twice, or one the uploaded list does not have (a duplicate upload,
    a video added by hand, or the leftover row of a deleted video)
A playlist YouTube will not read is reported and the others are still checked.

Prints the report and exits 0 when everything matches, 1 when it found a problem or could not
ask YouTube. Costs about 2 quota units per playlist plus 2 per 50 more videos.

Usage:
  python scripts/check_youtube.py
"""
import glob
import os
import re
import sys
import urllib.error
import urllib.parse

from upload_youtube import NETWORK_ERRORS, access_token, api_get, error_body

VIDEOS_URL = "https://www.googleapis.com/youtube/v3/videos?part=status&maxResults=50&id="
PLAYLIST_URL = "https://www.googleapis.com/youtube/v3/playlistItems?part=contentDetails&maxResults=50&playlistId="
DEFAULT_UPLOADED = "state/uploaded.txt"


def playlists():
    """(workflow, playlist id, uploaded list) for every workflow that uploads into a playlist."""
    found = []
    for wf in sorted(glob.glob(".github/workflows/*.yml")):
        text = open(wf, encoding="utf-8").read()
        pid = re.search(r'^\s*YOUTUBE_PLAYLIST_ID:\s*"([^"]*)"', text, re.M)
        if not pid or not pid.group(1).strip():
            continue
        up = re.search(r'^\s*UPLOADED_FILE:\s*"([^"]*)"', text, re.M)
        found.append((os.path.basename(wf), pid.group(1).strip(), up.group(1) if up else DEFAULT_UPLOADED))
    return found


def read_uploaded(path, problems):
    """({key: (video id, privacy)}, every video id in the file) from an uploaded list; bad and
    repeated lines go to problems. The ids include one a repeated key hid, so it is not also
    reported as missing from the list."""
    rows, seen_ids = {}, {}
    if not os.path.exists(path):
        return rows, set()
    with open(path) as f:
        for i, line in enumerate(f, 1):
            parts = line.split()
            if not parts:
                continue
            if len(parts) != 3:
                problems.append(f"{path} line {i} is not `key videoId privacy`: {line.strip()!r}")
                continue
            key, vid, privacy = parts
            if key in rows:
                problems.append(f"{path} lists {key} twice ({rows[key][0]} and {vid})")
            if vid in seen_ids:
                problems.append(f"{path} lists video {vid} twice ({seen_ids[vid]} and {key})")
            rows[key], seen_ids[vid] = (vid, privacy), key
    return rows, set(seen_ids)


def video_status(token, ids):
    """{video id: status resource} for the ids YouTube still has."""
    found = {}
    for i in range(0, len(ids), 50):
        d = api_get(token, VIDEOS_URL + ",".join(ids[i:i + 50]))
        for item in d.get("items", []):
            found[item["id"]] = item["status"]
    return found


def playlist_videos(token, pid):
    """The video ids in a playlist, in order, repeats kept."""
    vids, page = [], ""
    while True:
        d = api_get(token, PLAYLIST_URL + urllib.parse.quote(pid) + (f"&pageToken={page}" if page else ""))
        vids += [item["contentDetails"]["videoId"] for item in d.get("items", [])]
        page = d.get("nextPageToken")
        if not page:
            return vids


def check(token):
    problems, lines, owner = [], [], {}
    found = playlists()
    if not found:  # run from another folder, or the env lines changed shape: never a silent pass
        problems.append("no playlist found in .github/workflows/*.yml (run from the repo root; "
                        'the workflows must hold YOUTUBE_PLAYLIST_ID: "..." lines)')
    for wf, pid, path in found:
        rows, listed = read_uploaded(path, problems)
        for key, (vid, _) in rows.items():
            if vid in owner and owner[vid] != path:
                problems.append(f"video {vid} is in both {owner[vid]} and {path}")
            owner[vid] = path
        # One playlist YouTube will not read (a wrong id, say) is reported; the others still run.
        try:
            status = video_status(token, [vid for vid, _ in rows.values()])
            in_playlist = playlist_videos(token, pid)
            extra = sorted(set(in_playlist) - listed)
            extra_status = video_status(token, extra)
        except urllib.error.HTTPError as e:
            problems.append(f"{wf}: YouTube answered {e.code} for playlist {pid}: {error_body(e)}")
            continue
        except (*NETWORK_ERRORS, KeyError, ValueError) as e:  # a timeout, or an answer of another shape
            problems.append(f"{wf}: could not read playlist {pid}: {e!r}")
            continue
        for key, (vid, privacy) in rows.items():
            where = f"{path} {key} ({vid})"
            st = status.get(vid)
            if st is None:
                problems.append(f"{where}: not on YouTube any more")
                continue
            if st.get("uploadStatus") != "processed":
                problems.append(f"{where}: upload status is {st.get('uploadStatus')}"
                                + (f" ({st.get('failureReason') or st.get('rejectionReason')})"
                                   if st.get("failureReason") or st.get("rejectionReason") else ""))
            if st.get("privacyStatus") != privacy:
                problems.append(f"{where}: is {st.get('privacyStatus')}, recorded as {privacy}")
            if vid not in in_playlist:
                problems.append(f"{where}: not in playlist {pid} ({wf})")
        for vid in sorted(set(in_playlist)):
            if in_playlist.count(vid) > 1:
                problems.append(f"playlist {pid} ({wf}) holds {vid} {in_playlist.count(vid)} times")
        for vid in extra:
            if vid in extra_status:
                problems.append(f"playlist {pid} ({wf}) holds {vid}, which {path} does not list "
                                "(a duplicate upload, or added by hand)")
            else:  # a deleted video keeps its row until removed (playlist, "Show unavailable videos")
                problems.append(f"playlist {pid} ({wf}) still has a row for deleted video {vid}; "
                                "remove it in Studio")
        lines.append(f"{wf}: {len(rows)} recorded, {len(in_playlist)} in playlist {pid}")
    return problems, lines


def main():
    token = access_token()
    try:
        problems, lines = check(token)
    except urllib.error.HTTPError as e:
        print(f"ERROR: YouTube answered {e.code}: {error_body(e)}")
        return 1
    except (*NETWORK_ERRORS, KeyError, ValueError) as e:
        print(f"ERROR: could not finish the check: {e}")
        return 1
    print("\n".join(lines))
    if problems:
        print(f"\n{len(problems)} problem(s):")
        print("\n".join(f"- {p}" for p in problems))
        return 1
    print("\nEverything matches.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
