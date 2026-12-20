# How this project behaves

The reference for any agent or person picking up this repo: what it produces, how each
piece runs, the contracts between pieces, and the traps. It describes the code as it is.
`README.md` is the human introduction; `docs/change-log/` is the history and the reasons.
When the two disagree with the code, the code wins and this file gets fixed.

Last reviewed against the code: 2026-12-16.

## 1. What the project is

A GitHub repo that renders Quran videos with Python, Pillow and ffmpeg and uploads them
to one YouTube channel, "The Light | المصباح" (`@TheLightMisbah`), with no one watching.
Five playlists, each with its own data, renderer and workflow:

| Playlist | Data | Renderer | Workflow | Playlist id | Uploads |
|---|---|---|---|---|---|
| Tafseer (one ayah per video) | `episodes/NNN.json` | `scripts/render.py` | `render.yml` | `PLJamlZtnhzsY` | 5 a day (3 while dua Shorts are left) |
| 99 Names of Allah | `names/NNN.json` | `scripts/render_names.py` | `names.yml` | `PLXsWnv9xvb4s` | 2 a day (1 while dua Shorts are left), ends after 99 |
| Daily & Weekly Surahs | `surahs/<item>.json` | `scripts/render_surahs.py` | `surahs.yml` | `PLWs68PqCcLwE` | manual only |
| Duas of the Prophets | `duas/duas.json` | `scripts/render_duas.py` | `duas.yml` | `PLbUMFvADpaFg` | 1 a day, ends after 36 |
| Dua Shorts (no playlist) | `duas/duas.json` | `scripts/render_tiktok_duas.py` | `shorts_duas.yml` | none | 3 a day, duas 4 to 35 (33 and 35 skipped) |
| Juz Amma Memorization | `juz_amma/juz_amma.json` | `scripts/render_juz_amma.py` | `juz_amma.yml` | `PLEl6U5x6L_8Y` | 1 a day, ends after 37 |

Everything is free: the Quran Foundation v4 API (`https://api.quran.com/api/v4`, no key),
EveryAyah.com recitations, GitHub Actions. The channel's upload limit is not fixed: from
2026-12-09 to 12, YouTube refused uploads ("exceeded the number of videos",
`uploadLimitExceeded`) with 10, 11 or 12 uploads in the 24 hours before, and accepted every
upload with 9 or fewer before it. So the schedule is 9 a day (while dua Shorts are left: tafseer 3,
names 1, duas 1, juz amma 1 and 3 Shorts) and the scheduler starts a run
only with 9 or fewer in the last 24 hours (`CAP=10`, section 5). The YouTube API quota is the
second limit: uploads have their own bucket (100 a day), but each tafseer upload spends about
900 of the 10,000 daily units (two caption tracks at 400, thumbnail 50, playlist 50) and every
other upload about 100, so the schedule uses about 4,900.

Where each series stands is never written here (it changes hourly). Read it from the
state files in section 4 and from `ls episodes | sort -n | tail -1`.

## 2. Repo map

- `episodes/` tafseer episode files, `001.json` upward, contiguous ids (3822 at last review)
- `names/` 99 name files, `list.json`, `audio/` (98 `.m4a` clips plus `manifest.json`)
- `surahs/` four surah files (`kahf`, `mulk`, `kursi`, `baqarah_end`) and `reciters.json` (32 reciters)
- `duas/duas.json` 35 duas over 38 ayat; `juz_amma/juz_amma.json` 37 surahs, 564 ayat
- `scripts/` all code (section 6 to 10); `tests/` two files that must FAIL their checks
- `state/` pointers and uploaded lists, committed by the workflows (section 4)
- `.github/workflows/` one workflow per playlist plus `scheduler.yml`, `youtube_check.yml`, `tiktok.yml`, `tiktok_duas.yml` and `shorts_duas.yml` (section 10)
- `.claude/skills/episode-batch/` the only way to add tafseer episodes
- `CLAUDE.md` (project rules, loaded every session; points here) and `docs/change-log/README.md`
  (the log convention)
- `docs/` change log, setup guide (`YOUTUBE_SETUP_AR.md`), channel identity HTML, 99 Names plan,
  `PLAYLIST_IDEAS.md` (ideas for further playlists)
- Ignored by git: `drafts/` (fetched sources and hand-written lines), `out/` (renders), `.playwright-mcp/`

## 3. How a video gets published, end to end

1. **cron-job.org** job "Tafseer scheduler" POSTs `workflow_dispatch` for `scheduler.yml`
   every hour at :07. GitHub's own `schedule: 7 * * * *` stays as a backup (it fired once in
   18 hours on 2026-12-10). The job's fine-grained token **expires 2027-12-10**; after that
   only GitHub's unreliable timer remains.
2. **`scheduler.yml`** decides which playlist workflows are behind and starts them (section 5).
3. **The playlist workflow** checks out the tip of `main`, picks the next item from its
   state file, runs the gate (a check script), renders, uploads an artifact, uploads to
   YouTube, then commits the moved pointer and uploaded list back to `main`.
4. **`upload_youtube.py`** uploads, records `N videoId privacy` in the uploaded list, then
   sets thumbnail, captions and playlist (section 6).

The pointer moves only in the last step, only after the upload step succeeded. A failed
render or upload leaves the pointer where it was, so the next run retries the same item:
nothing is skipped, but a lasting failure stalls that playlist until fixed.

**Pausing uploads:** disable the workflow (Actions, the workflow, Disable workflow), not
`UPLOAD_TO_YOUTUBE: "false"`. With the flag off a scheduled run renders but commits no state,
so the scheduler sees the playlist still behind and starts it again every hour, all day,
rendering the same item each time.

## 4. State files

| File | Meaning | Written by |
|---|---|---|
| `state/next_episode.txt` | next tafseer episode to publish | `render.yml` |
| `state/uploaded.txt` | `N videoId privacy` per uploaded episode | `upload_youtube.py`, committed by `render.yml` |
| `state/names_next.txt`, `state/names_uploaded.txt` | same for 99 Names | `names.yml` |
| `state/duas_next.txt`, `state/duas_uploaded.txt` | same for Duas | `duas.yml` |
| `state/juz_amma_next.txt`, `state/juz_amma_uploaded.txt` | same for Juz Amma (uploaded list is created on first upload) | `juz_amma.yml` |
| `state/surahs_uploaded.txt` | keys `<item>-<round>` | `surahs.yml` |
| `state/tiktok_next.txt`, `state/tiktok_uploaded.txt` | next tafseer episode for TikTok, and `N zernioPostId` per posted episode (created on first post) | `tiktok.yml` |
| `state/tiktok_duas_next.txt`, `state/tiktok_duas_uploaded.txt` | same for duas 1 to 35 on TikTok | `tiktok_duas.yml` |
| `state/shorts_next.txt`, `state/shorts_uploaded.txt` | next dua for a YouTube Short (4 on 2026-12-20; moves past a skipped dua too), and `N videoId privacy` per Short (1 to 3 by the first, one-time runs) | `shorts_duas.yml` |
| `state/upload_pause_<workflow>.txt` | UTC epoch until which the scheduler starts nothing, written when YouTube refused that workflow's upload for the channel limit (one file per workflow, so two refusals never conflict; an old value is harmless); `upload_pause_shorts.txt` was first written by hand to hold uploads for the first Shorts (until 12:30 UTC on 2026-12-20) | the six upload workflows |

The uploaded lists are the dedupe record: a key already listed is skipped by the uploader
(exit 0, run green), and a run with no number steps past listed items before rendering
(section 6). Clearing a line re-uploads that item and leaves a dead row in the playlist.

## 5. The scheduler contract

`scheduler.yml` (concurrency group `tafseer-scheduler`, `actions: write`, built-in
`GITHUB_TOKEN`) runs `run_if_behind WORKFLOW "SLOTS" "COMMIT PREFIX" LEFT` for each playlist:

- `due` = number of slots (UTC `HHMM`) at or before now.
- `done_today` = commits among the newest 500 on `origin/main` whose own committer date (UTC)
  is today and whose subject starts with the prefix. Each commit's date is read, not
  `git log --since`, which stops at the first older commit: one commit with a skewed clock on
  top would hide the day's commits and read 0.
- `busy` = runs of that workflow, among its newest 10, not yet `completed`.
- Starts the workflow once if `LEFT=yes`, `busy=0`, `done_today < due`, no pause is running
  and the rolling count is under the cap. A failed `gh` call warns and skips that playlist for the hour; the others
  still run.
- **Rolling 24-hour cap:** `LAST24` = state commits of every playlist (surahs, manual runs and
  the Shorts' `Update shorts state after dua ` included) with a committer time in the last 24 hours, plus each run this scheduler finds
  running or starts as it goes. At `CAP=10` nothing starts and the run says "Held ... back";
  a later hour starts it. So a run starts only with 9 or fewer uploads before it, the most
  YouTube has always accepted. The normal schedule is 9 a day; a same slot that ran late
  yesterday can hold today's by an hour.
- **Pause after a refusal:** the newest `state/upload_pause_*.txt` value in the future means
  "Uploads paused until HH:MM UTC" and every playlist is held. A refused run writes now plus
  3 hours, so the first scheduler run after that starts again.
- **Shorts take 3 slots while left:** while some dua from `state/shorts_next.txt` to 35 is not
  in `state/shorts_uploaded.txt`, `render.yml` runs on 0300 0900 1500 and `names.yml` on 0730
  only; after that they go back to the slots below. The day the Shorts finish, tafseer and
  names catch up their two slots within `CAP`.

| Workflow | UTC slots | Riyadh | Commit prefix (contract) | LEFT when |
|---|---|---|---|---|
| `render.yml` | 0300 0600 0900 1200 1500 | 6, 9, 12, 15, 18 | `Update state after episode ` | some episode from the pointer to the highest file is not in `state/uploaded.txt` |
| `names.yml` | 0730 1330 | 10:30, 16:30 | `Update names state after name ` | some item from the pointer to 99 is not in the uploaded list |
| `duas.yml` | 1630 | 19:30 | `Update duas state after dua ` | same, to 36 |
| `juz_amma.yml` | 1700 | 20:00 | `Update juz amma state after video ` | same, to 37 |
| `shorts_duas.yml` | 0600 1200 1900 | 9, 15, 22 | `Update shorts state after dua ` | same, from `state/shorts_next.txt` to 35 |
| `tiktok.yml` | 0600 1200 1600 1900 | 9, 15, 19, 22 | `Update tiktok state after episode ` | some episode from `state/tiktok_next.txt` to the highest file is not in `state/tiktok_uploaded.txt` |
| `tiktok_duas.yml` | 0900 1730 | 12, 20:30 | `Update tiktok duas state after dua ` | same, from `state/tiktok_duas_next.txt` to 35 |

The two TikTok workflows go through `run_tiktok`, not `run_if_behind`: they post to TikTok, so
they are left out of `LAST24`, `CAP` and the YouTube pause (TikTok's own cap is 15 videos in 24
hours; 6 a day while the duas run). Tafseer 4 a day,
at hours Arabic-speaking viewers are on: a new account posting many near-identical videos
reaches fewer people, and it keeps the private repo well under GitHub Free's 2,000 Actions
minutes a month (scheduler about 720, YouTube about 540, TikTok about 240, plus roughly 100 for
the 35 duas, once); when they run out
every workflow stops, YouTube included. A held TikTok run commits nothing, so the next hour
starts the same item again.

`LEFT` skips uploaded items (`items_left`) because the workflow does: if the only items left
were uploaded ahead by hand, the run would end "done" without moving the pointer and the
scheduler would start an empty run every hour.

**Weekly YouTube check:** on Fridays (UTC) before 03:00, if `youtube_check.yml` has no run
created today and no upload run is still going (a catch-up from before midnight would show its
video in the playlist before its state commit), the scheduler starts it (so 00:07, with 01:07
and 02:07 as retries; a failed run counts as that day's run). It uploads
nothing, so it is outside the cap. See section 6.

`surahs.yml` is not scheduled. Missed slots are made up later the same UTC day, never
carried past midnight. Consequences:

- **Renaming a state commit message breaks scheduling**: the count stays at zero, so the
  scheduler starts that workflow every hour all day and runs into the channel cap.
- A manual run that uploads also commits the prefix, so it uses up one of the day's slots.
- Slots are per UTC day and the cap is per rolling 24 hours: after an outage the scheduler
  catches up only as far as the cap allows, so some of that day's slots may be lost at
  midnight rather than refused by YouTube. A manual run counts toward the cap too.
- The `juz_amma.yml` line must ship together with `juz_amma.yml`, its data, scripts and
  `state/juz_amma_next.txt`; otherwise `gh run list --workflow juz_amma.yml` fails the step
  (it is the last call, so earlier starts are unaffected).

## 6. Shared behaviour of the playlist workflows

All five follow one pattern:

- Trigger: `workflow_dispatch` only, with an optional number input (`episode`, `name_number`,
  `dua_number`, `video_number`; surahs requires both `item` and `round`).
- Env at the top: `YOUTUBE_PRIVACY` (all `public`), `UPLOAD_TO_YOUTUBE` (all `"true"`),
  `YOUTUBE_PLAYLIST_ID`, and except tafseer `UPLOADED_FILE` and `YOUTUBE_TAGS`.
- Concurrency: its own group (`tafseer-render`, `-names`, `-surahs`, `-duas`, `-juz-amma`),
  never cancelling, `queue: max`. A shared group would keep one pending run and drop the rest.
- Checkout `github.ref_name` with `fetch-depth: 0`, so a queued run reads the latest state.
- Python 3.12; apt via a cache action: ffmpeg, libraqm0, Noto fonts; `pip install -r requirements.txt` (only Pillow).
- Pick: input number must be digits with no leading zero (`printf %03d` reads `010` as octal);
  with no input, the pointer's item is taken and then any item already in the uploaded list
  is stepped past (a hand run may have uploaded it; without this the uploader would skip it,
  the run would still commit its state, and the scheduler would count that slot as done).
  Past the end with no input, names, duas and juz amma set `done=true` and exit 0, while
  tafseer fails ("No episode file": add episodes); surahs has no pointer.
- Gate (none for surahs, whose text is fetched once and committed), render, artifact (30 days;
  surahs 7), upload. Missing `YT_CLIENT_ID`,
  `YT_CLIENT_SECRET` or `YT_REFRESH_TOKEN` fails the run, so the pointer cannot pass an item
  that was never uploaded.
- Save state: bump the pointer only for a run started without a number that really uploaded;
  `git add state/`, commit, then up to 3 tries of `pull --rebase` and push, 15 s apart. When
  the uploader reports `refused=true` (YouTube's upload limit), the pointer stays, the step
  writes `state/upload_pause_<workflow>.txt` (now plus 3 hours) and commits it as
  `Pause uploads 3 hours, YouTube upload limit (... not uploaded)`, a message the scheduler
  neither counts as an upload nor as a done slot. The run is green and opens no issue; the
  close-issue step skips it too.
- Issues: a failure opens or comments on `Scheduled run failed: <kind> N` (`episode`, `name`,
  `dua`, `juz amma`; surahs uses one issue per item, `surahs <item>`, taken from the inputs so a
  failed pick still names it); a later success for that item closes it. A new issue ends with
  `@<repository owner>`, so GitHub emails the owner; the owner is then subscribed, so each
  "Failed again" comment emails too (a playlist that keeps failing retries, and emails, every
  hour until midnight UTC, since a failed run commits nothing).
- `UPLOAD_TO_YOUTUBE: "false"` is a render-only switch for a manual run; see section 3 for why
  it is not a way to pause the schedule.

**`youtube_check.yml` and `scripts/check_youtube.py`** (weekly, read-only, about 2 quota
units per playlist plus 2 per 50 more videos). It finds the playlists by reading `YOUTUBE_PLAYLIST_ID: "..."` and `UPLOADED_FILE: "..."`
from each workflow (no `UPLOADED_FILE` means `state/uploaded.txt`), then reports: a malformed
line or a key or video id listed twice in an uploaded list; a video id in two lists; a
recorded video that is gone, not `processed`, or whose privacy differs from the one recorded;
a recorded video missing from its playlist (the uploader's playlist step only warns); and a
playlist video listed twice or absent from the list (a duplicate upload, added by hand, or the
leftover row of a deleted video, named as such). A playlist YouTube will not read is reported
and the rest are still checked. Problems, or a check that could not finish (missing secret,
API error), open or comment on
the issue "YouTube check found problems", mentioning the owner; a clean run closes it. It
changes nothing. A manual upload running while it reads can show as a playlist video not
in the list; run it again once that upload has committed.

## 7. `scripts/upload_youtube.py`

Usage `upload_youtube.py VIDEO META N`. Env: the three secrets, `YOUTUBE_PRIVACY` (default
`private`), `YOUTUBE_PLAYLIST_ID`, `UPLOADED_FILE` (default `state/uploaded.txt`),
`YOUTUBE_TAGS` (default `Quran,Tafsir`), `YOUTUBE_CHANNEL_URL`, `DRY_RUN=1` (prints the
request body and exits 0 before any token use; no workflow sets it).

Order: an invalid `YOUTUBE_PRIVACY` or a missing video fails first; skip if `N` is in the
uploaded list; read metadata (line 1 title, rest description);
title over 100 chars becomes 97 plus "...", `<` and `>` stripped; description cut to 4900
bytes; footer added (channel link, playlist link, "Previous episode" link from the uploaded
list); tags = `YOUTUBE_TAGS` plus `<stem>_tags.txt`, deduplicated, about 480 chars; category
27 (Education), `selfDeclaredMadeForKids: false`; refresh token; **duplicate-title check**
against the channel's newest 100 uploads (a match is recorded instead of uploaded, and gets
no thumbnail, captions or playlist insert: add those by hand; an API error in the check only
warns and the upload goes ahead); resumable upload, 3 attempts 30 s then 60 s apart, retried
on 308, 408, 429, 500, 502, 503, 504 and network errors (`NETWORK_ERRORS`: `URLError`,
`OSError`, `http.client.HTTPException`). Between tries the session is asked what it holds:
done (return the video), partial (resume from the reported byte), gone (404 or 410: new
session) or unknown (the query failed: keep the session and ask again before sending
anything, so a video that may have arrived is never sent twice; still unknown after the last
try fails the run, and the next run's title check finds the video if it did arrive);
`record()`; then thumbnail
(`<stem>_thumb.jpg`, needs the phone-verified channel), captions (`<stem>.ar.srt`,
`.en.srt`, needs `youtube.force-ssl`) and playlist insert, each only a warning on an API or
network error: once `record()` has run, failing the run would leave the uploaded list
uncommitted and invite a second upload.

A non-transient error whose body holds `uploadLimitExceeded` is not a failure: the uploader
warns, appends `refused=true` to `$GITHUB_OUTPUT` and exits 0 with nothing recorded (section 6
for what the workflow does with it).

Exit codes: 0 success, skip, dry run, found on channel or refused for the upload limit; 1 failure; 2 bad usage.

Trap: anything that can fail after `record()` must be caught the same way. The
duplicate-title check is the only other guard, and renaming an uploaded video defeats it.

`scripts/get_refresh_token.py` (run locally once) prints the refresh token; it must request
both `youtube.upload` and `youtube.force-ssl`.

### TikTok: `scripts/upload_tiktok.py` and `tiktok.yml`

Tafseer episodes also go to the channel's TikTok account, from episode 1 in order, through
Zernio's API (`https://zernio.com/api/v1`, free for up to 2 accounts). TikTok's own Content
Posting API needs a person to confirm every post, so the repo has no TikTok app of its own.
`scheduler.yml` starts `tiktok.yml` 4 times a day (section 5), and it can be started by hand.
It renders with `scripts/render_tiktok.py`, not `render.py`: vertical 1080x1920; no title slide,
the video opens on the ayah with the recitation from the first second; a header (lamp, surah,
ayah) on every slide; text in a centred 820 px column between y 400 and 1380, clear of TikTok's
buttons and caption, shrunk to fit (ayah 84 down to 36 px, lines 60/42 down to 36/26) and split
into verse then translation slides when they cannot share one; every summary line kept, each
3.5 to 11 s (`chars/16`), sources 5 s. It writes `episode_NNN_tiktok.mp4`, the 1080x1920 cover
`episode_NNN_tiktok_thumb.jpg` and the caption `episode_NNN_tiktok.txt` (hook line, reference,
hashtags, sources, the YouTube link). `render_tiktok.py --check episodes/*.json` lays out every
slide without rendering and exits 1 if any text does not fit (all 6,236 fit on 2026-12-13, 12
ayah slides split in two). It imports `render`, so a change to `render`'s fonts, wrapping or
colours reaches it. Secret `ZERNIO_API_KEY`; optional repo variable `ZERNIO_ACCOUNT_ID` (else the one connected
TikTok account is looked up, and none or several fails the run).

**Duas on TikTok:** `tiktok_duas.yml` posts duas 1 to 35 the same way, 2 a day from dua 1
(video 36, all the duas together, is not posted: too long for TikTok), with its own pointer
and list and `EXTERNAL_ID_PREFIX` `tafseer-tiktok-dua-`. It renders with
`scripts/render_tiktok_duas.py N OUT`, which imports `render_tiktok` (frame, header, safe zone,
fitting), `render_duas` (data, `REPEAT`) and `render_surahs` (per-ayah WAVs): no title slide,
the dua's ayah slides recited 3 times from the first second, each lasting its recitation, with
the transliteration and `1 / 3` under the text, then a 4 s silent credits slide. It writes
`dua_NNN_tiktok.mp4`, `_tiktok_thumb.jpg` (cover) and `_tiktok.txt` (caption: dua and
transliteration, who made it, the ayah and translation, hashtags, YouTube link).
`render_tiktok_duas.py --check` lays out all 35 (all fit on 2026-12-16, none split). TikTok
playlists cannot be set through Zernio or TikTok's posting API (Zernio has playlists for
YouTube only); a playlist is made by hand in the TikTok app.

Usage `upload_tiktok.py VIDEO META N`, `DRY_RUN=1` prints the caption and exits 0. Order: skip
if `N` is in `state/tiktok_uploaded.txt`; caption = metadata title, blank line, description,
cut to 2,200 characters. Every post carries `externalId` and `Idempotency-Key`
`EXTERNAL_ID_PREFIX` + N (default `tafseer-tiktok-episode-N`). Before uploading anything, Zernio is asked for that externalId on
the account (`GET /posts?externalId=`, kept for good, unlike the 24-hour key): a published post
is recorded and nothing is posted; one in progress is waited for; a failed one is re-published
with `POST /posts/{id}/retry`; one removed from TikTok (`cancelled`) fails the run for a person
to decide. Only with none: creator info must allow `PUBLIC_TO_EVERYONE` and `canPostMore`,
`POST /media/presign`, `PUT` of the MP4, `POST /posts` with `publishNow`, comments on, duets
and stitches off (or off when the creator disabled them), and the cover: `<video stem>_thumb.jpg`
uploaded the same way and sent as `video_cover_image_url` (best-effort: missing or failed, it
warns and TikTok picks a frame). A `409` still-processing is waited
for, a `409` duplicate content adopts `existingPostId`. The episode is recorded (`N zernioPostId`)
only when TikTok reports `published`: the run waits up to 10 minutes, then a post still
`pending`/`processing`/`uploading` is **held** (nothing recorded, `held=true`, exit 0, so
`tiktok.yml` keeps the pointer, saves nothing and opens no issue) and the next run finds it by
its externalId. Over 48 hours in progress, a refused post (`207` or `failed`) or any other
error fails the run with nothing recorded. Network errors and 408/429/5xx get three tries.
Episode 1 was posted before externalId was added: only its line in the list guards it.

## 8. Tafseer episodes

**Rules for content** (README "Rules for every episode"): explanations only from named
tafsir; at least 2 tafsirs, default al-Sa'di (Arabic, API 91) and Ibn Kathir abridged
(English, API 169), al-Muyassar (API 16) as fallback; every line lists its `source_ids`;
every source keeps a verbatim `excerpt`; cross-language lines are the channel's translation.

**Adding episodes: only through the `episode-batch` skill** (thirty ayat per batch, Docker
measurement before commit, the user pushes). The tools:

- `scripts/batch_tools.py next` (needs the API) prints the next range and the exact commands,
  and lists lines files written but not built; after 114:6 it says the series is complete.
  When a surah ends inside the batch, the "continues with" hint is not capped at the next
  surah's length (it printed 60:1 to 60:22; Al-Mumtahanah has 13 ayat): fetch a third surah.
- `scripts/make_episodes.py fetch S A B` writes `drafts/S_A.json` per ayah (Uthmani text,
  Saheeh International id 20, two tafsirs). A source under `MIN_SOURCE_CHARS = 90` is swapped
  for al-Muyassar; a 404 counts as empty; fewer than 2 usable sources exits. Re-running
  fetch **overwrites a draft**, including a hand-made al-Muyassar replacement.
- Hand-written `drafts/S_A.lines.json`: two hooks, 3 to 5 lines, each with `source_ids` and
  `quotes` (exact passages).
- `scripts/batch_tools.py dump / check / span` read sources and lint lines: `check` wants 3 to
  5 lines, hooks of 60 chars or fewer with no em dash and no trailing period, no em dash in
  lines, every quote verbatim, every source used, and the row estimate at 67 Arabic chars per row.
- `make_episodes.py build S A B` checks every quote verbatim (diacritics and whitespace
  ignored), writes `episodes/NNN.json` with id = highest id plus 1, runs
  `check_sources.py`, deletes the file on failure. Ayat that already have an episode are
  skipped, so editing a lines file never changes a built episode: patch both.
- `batch_tools.py review` (ids contiguous, verse order, titles) and `measure` (draws every
  line slide with the real fonts and fails any whose text ends below 880 px; must run in
  Docker `python:3.12-bookworm` with libraqm0 and Noto fonts). Neither checks thumbnails.

**Gate:** `scripts/check_sources.py FILE...` requires `id, ayahs, ayah_text_ar, title_ar,
title_en, sources, summary`; `ayahs` like `2:255` or `2:255-257`; every source with
`id, name_ar, name_en, author, url (https), passage_ref, retrieved, excerpt`; at least 2
sources, all used; every line `ar`, `en`, `source_ids`; a `translation_en` needs
`translation_edition` and `translation_translator`. It checks the excerpt is present, not
that it is verbatim (that happens only in `build`). `tests/fails_one_source.json` must fail.

**Render:** `scripts/render.py EPISODE.json OUT_DIR`, 1920x1080, 30 fps (not a Short).
Slides: title 3 s (silent); ayah slide (Arabic auto-sized 96 down to 40 px; if verse and
translation do not fit, two slides, verse then translation; a verse too long even at 40 px
overflows silently); one slide per summary line, `clamp(chars/14, 4, 14)` s, **no
auto-fit**: text must end above 880 px (the credit line sits at 890); `batch_tools.may_overlap`
estimates it as `170 + ar_rows*96 + 80 + en_rows*58` and `measure` checks it with real text; sources
slide 7 s. Recitation is EveryAyah `Alafasy_128kbps`, from the ayah slide looping to the
end with a 1.5 s fade; EveryAyah down means the render fails. ﷺ in a translation is drawn
as "peace be upon him" (the English font has no glyph); never put ﷺ in an `en` string.
English text wraps with `render.wrap_en` (`textwrap`, `break_on_hyphens=False`), so a hyphenated
word such as "al-Hasan" never splits across rows; it is shared by every renderer that imports
`render`, and `may_overlap` counts rows the same way.
Outputs: `episode_NNN.mp4`, `_metadata.txt`, `_thumb.jpg` (1280x720), `_tags.txt`,
`.ar.srt`, `.en.srt`, and a `frames_NNN/` work folder. Thumbnail: the Arabic hook at 100 px
down to 56 px, at most 3 rows (balanced like the line slides), and small enough that its last
row ends 16 px above the gold surah label. Needs ffmpeg and ffprobe; each EveryAyah file gets
3 tries with a 60 s timeout. Title: first of five forms that fits 100 chars. Description over
`MAX_DESCRIPTION_BYTES = 4600` drops the ayah text, then fails; 4600 leaves room for the
uploader's footer under its 4900 cut. Fonts are resolved at import, so `import render`
fails on a machine without Noto fonts.

## 9. 99 Names

One video per name in the order of Jami' at-Tirmidhi 3507. Kinds: 72 `name` (the name
occurs in an ayah), 22 `verb`, 5 `hadith` (not in the Quran). Plan and reviewer copy:
`docs/plans/99-names-of-allah.md` (partly outdated, see section 13) and `99-names-review.md`.

- `scripts/make_names.py fetch|build [FIRST LAST]` from `names/list.json`; build checks
  quotes verbatim, finds the per-word clip position, HEAD-checks CDN clips, runs
  `check_names.py`, deletes on failure. `fetch-audio` (manual) pulls Wikimedia Commons
  clips (CC BY-SA 4.0, 2 s between requests, our n maps to Commons n-1 up to 67, n from 68);
  name 1 uses a qurancdn word clip.
- `scripts/check_names.py files... [--verify-text]` (needs ffprobe): id matches filename,
  kind rules, hadith grading (`GRADE_RE`: Sahih, Hasan or Da'if, optionally graders in brackets,
  each from the `GRADERS` list such as "al-Albani"; anything else in the brackets, a note like
  "to confirm" or "TO CONFIRM", fails, and a new grader is added to that list), word and character caps on the explanation, clip exists and is 0 to 8 s,
  title 100 chars, no trailing period, no em dash. `tests/fails_names.json` must fail.
- `scripts/names_audio.py`: word position counts real words only (the API's own
  position counts pause marks; per the 2026-12-09 change-log entry 24 of 71 clips were 404).
  `download` gives each word clip and name 1's clip 3 tries.
- `scripts/names_tools.py measure|review` (measure in Docker).
- `scripts/render_names.py`: title (name clip, pause, slowed repeat), explanation, ayah with
  word clip then Alafasy looping to the end (or a silent hadith slide), sources. Each clip is
  downloaded once and reused for both the slide lengths and the track. Description states
  `NAMES_VIDEO_LICENCE` (set to `CC BY-SA 4.0` in `names.yml`), max 4500 bytes;
  `WORD_RECITER` (empty in `names.yml`) names the word-clip reciter in the credit. Outputs
  `name_NNN.mp4`, `_metadata.txt`, `_thumb.jpg` (no captions, no tags file).
- `make_names.py build` overwrites `names/NNN.json` (no skip), and every `fetch` (names, surahs,
  duas, juz amma) overwrites its committed JSON, so hand edits there are lost; the Juz Amma
  title spellings live in `COMMON_NAME_AR` for that reason.

## 10. Surahs, Duas, Juz Amma

**Surahs** (manual). `scripts/make_surahs.py fetch|reciters`; `render_surahs.py ITEM ROUND
OUT`, reciter = `reciters.json[(ROUND-1) % len(reciters)]` (32 today); titles say when the surah is read (`WHEN`
table with hadith references). One video per surah (decided 2026-12-10): round 1 (Sudais)
is live for all four. `surahs.yml` requires both `item` and `round`; there is no pointer
file, so no run can upload a second video unless someone types a new round. There is no gate:
before adding a reciter run `make_surahs.py reciters` and compare its `001001`, `018001` and
`067001` file lengths with the others (some include the Bismillah or isti'adha).

**Duas.** `scripts/make_duas.py fetch|check` (check is the gate: each label's letter
skeleton must be in its ayah, every MP3 present). `render_duas.py N OUT`: videos 1 to 35 a
title, the dua's ayah slides recited 3 times as a block, credits; video 36 all 38 ayat once,
one timestamp per dua (35), the first at 0:00 covering the title. Renders stop unless there
are exactly 35 duas.

**Juz Amma.** Video n = surah 115 - n (An-Nas first, An-Naba
37th), al-Husary `Husary_Muallim_128kbps` (each file ends with about 3 s for the learner to
repeat). `make_juz_amma.py fetch|check` (check is the gate). Slides: title, Bismillah, each
ayah 3 times with "Ayah k of n  |  Repetition r of 3" in the corners, a silent "whole surah"
slide, Bismillah, whole surah once, credits. One chapter per ayah, merged so none is under
10 s. Renders stop unless there are exactly 37 surahs. No "for kids"
wording anywhere (uploads are declared not made for kids). Titles use النبأ, الانفطار,
الانشقاق; the ayah text is untouched. Al-Falaq 5 is read from `juz_amma/audio/113005.flac`
(`REPAIRED` in `make_juz_amma.py`), not EveryAyah: every public copy of that file has two damaged
frames, and the repaired copy rebuilds the lost 52 ms so the length matches.

Both import `render_surahs` (`MAX_DESCRIPTION_BYTES` 4500, `LOUDNORM`, `fetch_ayah_wavs`
with its `download` retries, `seconds`), so a change there reaches three playlists. Titles stay at most 100 characters
by falling back through three forms (duas videos 1 to 35 and every Juz Amma video; duas
video 36 has one fixed title). Outputs `surah_<item>_<RRR>`, `dua_NNN`, `juz_amma_NNN`
(`.mp4`, `_metadata.txt`, `_tags.txt`, `_thumb.jpg`). The surahs, duas and juz amma
renderers, and `render_names.py`, take `--frames-only` (PNGs only, no audio, no network).
The `check` gates count any network error as a missing file (`make_surahs.has_file`), so an
EveryAyah outage fails the duas and juz amma gates; the next hour retries.

**YouTube Shorts of the duas.** `shorts_duas.yml` (no timer of its own; started by the
scheduler, section 5, 3 a day, or by hand with a number) renders one dua with
`render_tiktok_duas.py N OUT MAX_SECONDS` and uploads it public, in no playlist, titled with the
caption's hook plus `#Shorts`, listed in `state/shorts_uploaded.txt`. YouTube blocks worldwide
any Short over 1 minute with a Content ID claim, and Alafasy's recitation is claimed ("El Sheikh
Mashary Rashed El Afasi"): dua 2 at 84 s was blocked on 2026-12-20 and replaced by hand
(Studio) with a 57 s render recited twice. So with `MAX_SECONDS` (58 in the workflow) the
renderer recites 3, 2 or 1 times, the most that fits (no `1 / 1` counter, and the caption says
how many), and exits 3 with nothing written when once is already longer: duas 33 (65 s) and 35
(78 s). The workflow then moves the pointer under `Skip shorts dua N: ...`, which the scheduler
does not count. Without `MAX_SECONDS` (TikTok) nothing changes. Duas 1 to 3 went up on
2026-12-20 through an earlier one-time version of the workflow.

## 11. Editorial and text rules

- No em dashes in any text; no trailing period in titles or UI strings.
- Quotes are verbatim, never cut mid-word or at an apostrophe, never carrying verse braces
  or brackets; the line must restate what its quote says.
- Leave out Israelite, weak and mursal reports; give gradings for hadith.
- Credit "Quran data provided by Quran Foundation." in every description (scripts do it).
- Fonts: Noto Sans has no Arabic and no ﷺ; Noto Naskh Arabic has no `|`, `(` or `)`, so
  Arabic strings use commas.
- YouTube shows chapters only when the first is at 0:00, there are at least 3, and none is
  under 10 s; otherwise it drops them all.

## 12. Traps (do not break)

1. State commit messages are the scheduler's counter (section 5).
2. Pointers move only after a real upload; never move one on a failed or skipped upload.
3. Tafseer ids are contiguous and in verse order; build appends after the highest id, so a
   middle episode cannot be rebuilt by `build`. `batch_tools` parses ids from filenames,
   `make_episodes` from file contents: keep them equal.
4. Slide geometry (880 px, 62/42 px fonts, 64 chars per English row, no break at hyphens) is shared by
   `render.py`, the `batch_tools.may_overlap` estimate and the `measure` limit; change all
   three or none.
5. `MAX_DESCRIPTION_BYTES` values are coupled to the uploader's footer and 4900 cut.
6. Daily load is 9, and the scheduler starts a run only with 9 or fewer uploads in the last
   24 hours (`CAP=10`); YouTube's limit moves and has refused at 10. A new scheduled playlist
   needs the slots, `CAP` and the API quota (section 1) revisited. An upload YouTube still
   refuses for the limit is not a failure: it keeps its pointer and pauses every playlist for
   3 hours. Never rename `uploadLimitExceeded` handling or the pause file names without the
   scheduler's `state/upload_pause_*.txt` read.
7. Never clear an uploaded list to "retry" an item: it re-uploads and leaves a dead
   playlist row.
8. The cron-job.org token expires 2027-12-10.
9. `check_youtube.py` reads `YOUTUBE_PLAYLIST_ID` and `UPLOADED_FILE` from the workflows as
   `KEY: "value"` lines; written another way, that playlist drops out of the weekly check.
10. `tiktok.yml` and `tiktok_duas.yml` must never get a `YOUTUBE_PLAYLIST_ID` line (the weekly
    check would read their TikTok list as a YouTube one), and their commit messages ("Update
    tiktok state after episode N", "Update tiktok duas state after dua N") must not match the
    scheduler's YouTube counter patterns. `tiktok_duas.yml` must keep its own
    `EXTERNAL_ID_PREFIX`: with the default, dua N would find tafseer episode N's post and record
    it instead of posting.

## 13. Known gaps between docs and code (as of last review)

- Noto Naskh Arabic (fonts-noto-core 20201225, the same on Debian 12 and Ubuntu 24.04) has no
  glyph for ASCII `(`, `)` or `-`, so an Arabic summary line containing them draws boxes, in the
  YouTube and TikTok videos alike. Two lines have them: episode 1 line 3 (`(59:22-24)`) and
  episode 5332 line 3 (`(قِبَلَه)`, `(قَبْلَه)`). Fixing the text goes through the episode review.
- The four live surah videos (round 1) have "a new recitation every night/Friday" burned into
  their credits slide; the code no longer draws it. Only replacing those videos would change it.

## 14. Keeping this current

This file must describe the code as it is after every change. The rule:

- **Whenever you add or correct a change-log entry, update this file in the same change**
  if the entry changes anything described here (a contract, a slot, a playlist, a file, a
  limit, a trap). Update "Last reviewed" at the top. If the entry changes nothing here
  (a routine episode batch, for example), leave this file alone.
- Fix a line in section 13 when its gap is closed, and add one when you find a new gap.
- A Claude Code hook (`.claude/hooks/behavior-doc-reminder.sh`, set in
  `.claude/settings.json`, needs `jq`) reminds the agent of this rule after any Write or Edit
  to `docs/change-log/`, and again at `git commit` when the change log is staged (or about
  to be, through `git add` or `commit -a`) without this file. Edits made through the shell
  are only caught at commit.
