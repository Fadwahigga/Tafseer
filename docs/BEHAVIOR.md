# How this project behaves

The reference for any agent or person picking up this repo: what it produces, how each
piece runs, the contracts between pieces, and the traps. It describes the code as it is.
`README.md` is the human introduction; `docs/change-log/` is the history and the reasons.
When the two disagree with the code, the code wins and this file gets fixed.

Last reviewed against the code: 2026-12-11.

## 1. What the project is

A GitHub repo that renders Quran videos with Python, Pillow and ffmpeg and uploads them
to one YouTube channel, "The Light | المصباح" (`@TheLightMisbah`), with no one watching.
Five playlists, each with its own data, renderer and workflow:

| Playlist | Data | Renderer | Workflow | Playlist id | Uploads |
|---|---|---|---|---|---|
| Tafseer (one ayah per video) | `episodes/NNN.json` | `scripts/render.py` | `render.yml` | `PLJamlZtnhzsY` | 5 a day |
| 99 Names of Allah | `names/NNN.json` | `scripts/render_names.py` | `names.yml` | `PLXsWnv9xvb4s` | 3 a day, ends after 99 |
| Daily & Weekly Surahs | `surahs/<item>.json` | `scripts/render_surahs.py` | `surahs.yml` | `PLWs68PqCcLwE` | manual only |
| Duas of the Prophets | `duas/duas.json` | `scripts/render_duas.py` | `duas.yml` | `PLbUMFvADpaFg` | 1 a day, ends after 36 |
| Juz Amma Memorization | `juz_amma/juz_amma.json` | `scripts/render_juz_amma.py` | `juz_amma.yml` | `PLEl6U5x6L_8Y` | 1 a day, ends after 37 |

Everything is free: the Quran Foundation v4 API (`https://api.quran.com/api/v4`, no key),
EveryAyah.com recitations, GitHub Actions. The channel accepts only about 11 to 12 uploads
per rolling 24 hours ("exceeded the number of videos"); the schedule uses 10.

Where each series stands is never written here (it changes hourly). Read it from the
state files in section 4 and from `ls episodes | tail`.

## 2. Repo map

- `episodes/` tafseer episode files, `001.json` upward, contiguous ids (3822 at last review)
- `names/` 99 name files, `list.json`, `audio/` (98 `.m4a` clips plus `manifest.json`)
- `surahs/` four surah files (`kahf`, `mulk`, `kursi`, `baqarah_end`) and `reciters.json` (32 reciters)
- `duas/duas.json` 35 duas over 38 ayat; `juz_amma/juz_amma.json` 37 surahs, 564 ayat
- `scripts/` all code (section 6 to 10); `tests/` two files that must FAIL their checks
- `state/` pointers and uploaded lists, committed by the workflows (section 4)
- `.github/workflows/` one workflow per playlist plus `scheduler.yml`
- `.claude/skills/episode-batch/` the only way to add tafseer episodes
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

The pointer moves only in the last step, only after a real upload. A failed render or upload
leaves the pointer where it was, so the next run retries the same item: nothing is skipped,
but a lasting failure stalls that playlist until fixed.

## 4. State files

| File | Meaning | Written by |
|---|---|---|
| `state/next_episode.txt` | next tafseer episode to publish | `render.yml` |
| `state/uploaded.txt` | `N videoId privacy` per uploaded episode | `upload_youtube.py`, committed by `render.yml` |
| `state/names_next.txt`, `state/names_uploaded.txt` | same for 99 Names | `names.yml` |
| `state/duas_next.txt`, `state/duas_uploaded.txt` | same for Duas | `duas.yml` |
| `state/juz_amma_next.txt`, `state/juz_amma_uploaded.txt` | same for Juz Amma (uploaded list is created on first upload) | `juz_amma.yml` |
| `state/surahs_uploaded.txt` | keys `<item>-<round>` | `surahs.yml` |

The uploaded lists are the dedupe record: a key already listed is skipped (exit 0, run green).
Clearing a line re-uploads that item and leaves a dead row in the playlist.

## 5. The scheduler contract

`scheduler.yml` (concurrency group `tafseer-scheduler`, `actions: write`, built-in
`GITHUB_TOKEN`) runs `run_if_behind WORKFLOW "SLOTS" "COMMIT PREFIX" LEFT` for each playlist:

- `due` = number of slots (UTC `HHMM`) at or before now.
- `done_today` = commits on `origin/main` since 00:00 UTC whose subject starts with the prefix.
- `busy` = runs of that workflow not yet `completed`.
- Starts the workflow once if `LEFT=yes`, `busy=0` and `done_today < due`.

| Workflow | UTC slots | Riyadh | Commit prefix (contract) | LEFT when |
|---|---|---|---|---|
| `render.yml` | 0600 0900 1200 1500 1800 | 9, 12, 15, 18, 21 | `Update state after episode ` | `episodes/<next>.json` exists |
| `names.yml` | 0730 1030 1330 | 10:30, 13:30, 16:30 | `Update names state after name ` | `names_next <= 99` |
| `duas.yml` | 1630 | 19:30 | `Update duas state after dua ` | `duas_next <= 36` |
| `juz_amma.yml` | 1700 | 20:00 | `Update juz amma state after video ` | `juz_amma_next <= 37` |

`surahs.yml` is not scheduled. Missed slots are made up later the same UTC day, never
carried past midnight. Consequences:

- **Renaming a state commit message breaks scheduling**: the count stays at zero, so the
  scheduler starts that workflow every hour all day and runs into the channel cap.
- A manual run that uploads also commits the prefix, so it uses up one of the day's slots.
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
  past the end with no input, names, duas and juz amma set `done=true` and exit 0, while
  tafseer fails ("No episode file": add episodes); surahs has no pointer.
- Gate (none for surahs, whose text is fetched once and committed), render, artifact (30 days;
  surahs 7), upload. Missing `YT_CLIENT_ID`,
  `YT_CLIENT_SECRET` or `YT_REFRESH_TOKEN` fails the run, so the pointer cannot pass an item
  that was never uploaded.
- Save state: bump the pointer only for a run started without a number that really uploaded;
  `git add state/`, commit, then up to 3 tries of `pull --rebase` and push, 15 s apart.
- Issues: a failure opens or comments on `Scheduled run failed: <kind> N`; a later success
  for that item closes it.

## 7. `scripts/upload_youtube.py`

Usage `upload_youtube.py VIDEO META N`. Env: the three secrets, `YOUTUBE_PRIVACY` (default
`private`), `YOUTUBE_PLAYLIST_ID`, `UPLOADED_FILE` (default `state/uploaded.txt`),
`YOUTUBE_TAGS` (default `Quran,Tafsir`), `YOUTUBE_CHANNEL_URL`, `DRY_RUN=1` (prints the
request body and exits 0 before any token use; no workflow sets it).

Order: skip if `N` is in the uploaded list; read metadata (line 1 title, rest description);
title over 100 chars becomes 97 plus "...", `<` and `>` stripped; description cut to 4900
bytes; footer added (channel link, playlist link, "Previous episode" link from the uploaded
list); tags = `YOUTUBE_TAGS` plus `<stem>_tags.txt`, deduplicated, about 480 chars; category
27 (Education), `selfDeclaredMadeForKids: false`; refresh token; **duplicate-title check**
against the channel's newest 100 uploads (a match is recorded instead of uploaded);
resumable upload, 3 attempts, retried on 308, 408, 429, 5xx and network errors, checking
the session between tries so nothing uploads twice; `record()`; then thumbnail
(`<stem>_thumb.jpg`, needs the phone-verified channel), captions (`<stem>.ar.srt`,
`.en.srt`, needs `youtube.force-ssl`) and playlist insert, each only a warning on an API or
network error: once `record()` has run, failing the run would leave the uploaded list
uncommitted and invite a second upload.

Exit codes: 0 success, skip, dry run or found on channel; 1 failure; 2 bad usage.

Trap: anything that can fail after `record()` must be caught the same way. The
duplicate-title check is the only other guard, and renaming an uploaded video defeats it.

`scripts/get_refresh_token.py` (run locally once) prints the refresh token; it must request
both `youtube.upload` and `youtube.force-ssl`.

## 8. Tafseer episodes

**Rules for content** (README "Rules for every episode"): explanations only from named
tafsir; at least 2 tafsirs, default al-Sa'di (Arabic, API 91) and Ibn Kathir abridged
(English, API 169), al-Muyassar (API 16) as fallback; every line lists its `source_ids`;
every source keeps a verbatim `excerpt`; cross-language lines are the channel's translation.

**Adding episodes: only through the `episode-batch` skill** (thirty ayat per batch, Docker
measurement before commit, the user pushes). The tools:

- `scripts/batch_tools.py next` prints the next range and the exact commands, and lists
  lines files written but not built.
- `scripts/make_episodes.py fetch S A B` writes `drafts/S_A.json` per ayah (Uthmani text,
  Saheeh International id 20, two tafsirs). A source under `MIN_SOURCE_CHARS = 90` is swapped
  for al-Muyassar; a 404 counts as empty; fewer than 2 usable sources exits. Re-running
  fetch **overwrites a draft**, including a hand-made al-Muyassar replacement.
- Hand-written `drafts/S_A.lines.json`: two hooks, 3 to 5 lines, each with `source_ids` and
  `quotes` (exact passages).
- `scripts/batch_tools.py dump / check / span` read sources and lint lines (hook 60 chars or
  fewer, no em dash, no trailing period, row estimate at 67 Arabic chars per row).
- `make_episodes.py build S A B` checks every quote verbatim (diacritics and whitespace
  ignored), writes `episodes/NNN.json` with id = highest id plus 1, runs
  `check_sources.py`, deletes the file on failure. Ayat that already have an episode are
  skipped, so editing a lines file never changes a built episode: patch both.
- `batch_tools.py review` (ids contiguous, verse order, titles) and `measure` (real fonts,
  must run in Docker `python:3.12-bookworm` with libraqm0 and Noto fonts).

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
auto-fit**: `170 + ar_rows*96 + 80 + en_rows*58` must stay under 880 px (the credit line
sits at 890), the same formula lives in `batch_tools.may_overlap` and `measure`; sources
slide 7 s. Recitation is EveryAyah `Alafasy_128kbps`, from the ayah slide looping to the
end with a 1.5 s fade; EveryAyah down means the render fails. ﷺ in a translation is drawn
as "peace be upon him" (the English font has no glyph); never put ﷺ in an `en` string.
Outputs: `episode_NNN.mp4`, `_metadata.txt`, `_thumb.jpg` (1280x720), `_tags.txt`,
`.ar.srt`, `.en.srt`. Title: first of five forms that fits 100 chars. Description over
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
- `scripts/check_names.py files... [--verify-text]`: id matches filename, kind rules,
  hadith grading, word and character caps on the explanation, clip exists and is 0 to 8 s,
  title 100 chars, no trailing period, no em dash. `tests/fails_names.json` must fail.
- `scripts/names_audio.py`: word position counts real words only (the API's own
  position counts pause marks, 24 of 71 were 404).
- `scripts/names_tools.py measure|review` (measure in Docker).
- `scripts/render_names.py`: title (name clip, pause, slowed repeat), explanation, ayah with
  word clip then Alafasy looping to the end (or a silent hadith slide), sources. Description
  states `NAMES_VIDEO_LICENCE` (set to `CC BY-SA 4.0` in `names.yml`), max 4500 bytes.

## 10. Surahs, Duas, Juz Amma

**Surahs** (manual). `scripts/make_surahs.py fetch|reciters`; `render_surahs.py ITEM ROUND
OUT`, reciter = `reciters.json[(ROUND-1) % 32]`; titles say when the surah is read (`WHEN`
table with hadith references). One video per surah (decided 2026-12-10): round 1 (Sudais)
is live for all four. `surahs.yml` requires both `item` and `round`; there is no pointer
file, so no run can upload a second video unless someone types a new round. Before adding a reciter, compare its
`001001` file length (some include the Bismillah or isti'adha).

**Duas.** `scripts/make_duas.py fetch|check` (check is the gate: each label's letter
skeleton must be in its ayah, every MP3 present). `render_duas.py N OUT`: videos 1 to 35 a
title, the ayah slides recited 3 times, credits; video 36 all 38 ayat once with timestamps.

**Juz Amma.** Video n = surah 115 - n (An-Nas first, An-Naba
37th), al-Husary `Husary_Muallim_128kbps` (each file ends with about 3 s for the learner to
repeat). `make_juz_amma.py fetch|check` (check is the gate). Slides: title, Bismillah, each
ayah 3 times with "Ayah k of n | Repetition r of 3", a silent "whole surah" slide,
Bismillah, whole surah once, credits. One chapter per ayah, merged so none is under 10 s. No "for kids"
wording anywhere (uploads are declared not made for kids). Titles use النبأ, الانفطار,
الانشقاق; the ayah text is untouched. Al-Falaq 5 is read from `juz_amma/audio/113005.flac`
(`REPAIRED` in `make_juz_amma.py`), not EveryAyah: every public copy of that file has two damaged
frames, and the repaired copy rebuilds the lost 52 ms so the length matches.

Both use `render_surahs.MAX_DESCRIPTION_BYTES` (4500). Titles stay under 100 characters by
falling back through three forms (duas videos 1 to 35 and every Juz Amma video; duas video
36 has one fixed title).

## 11. Editorial and text rules

- No em dashes in any text; no trailing period in titles or UI strings.
- Quotes are verbatim, never cut mid-word or at an apostrophe, never carrying verse braces
  or brackets; the line must restate what its quote says.
- Leave out Israelite, weak and mursal reports; give gradings for hadith.
- Credit "Quran data provided by Quran Foundation." in every description (scripts do it).
- Fonts: Noto Sans has no Arabic and no ﷺ; Noto Naskh Arabic has no `|`, `(` or `)`, so
  Arabic strings use commas.
- YouTube drops all chapters of a video if any chapter is under 10 s.

## 12. Traps (do not break)

1. State commit messages are the scheduler's counter (section 5).
2. Pointers move only after a real upload; never move one on a failed or skipped upload.
3. Tafseer ids are contiguous and in verse order; build appends after the highest id, so a
   middle episode cannot be rebuilt by `build`. `batch_tools` parses ids from filenames,
   `make_episodes` from file contents: keep them equal.
4. Slide geometry (880 px, 62/42 px fonts, 64 chars per English row) is shared by
   `render.py`, `batch_tools.may_overlap` and `measure`; change all three or none.
5. `MAX_DESCRIPTION_BYTES` values are coupled to the uploader's footer and 4900 cut.
6. Daily load is 10 of about 11 to 12 uploads; a new scheduled playlist or manual runs
   exhaust the cap, and refused uploads stall pointers until the window clears.
7. Never clear an uploaded list to "retry" an item: it re-uploads and leaves a dead
   playlist row.
8. The cron-job.org token expires 2027-12-10.

## 13. Known gaps between docs and code (as of last review)

- The four live surah videos (round 1) have "a new recitation every night/Friday" burned into
  their credits slide; the code no longer draws it. Only replacing those videos would change it.
- `docs/plans/99-names-of-allah.md` is the design record; its top note lists where the running
  setup differs. Trust this file and the workflow over its body.

## 14. Keeping this current

This file must describe the code as it is after every change. The rule:

- **Whenever you add or correct a change-log entry, update this file in the same change**
  if the entry changes anything described here (a contract, a slot, a playlist, a file, a
  limit, a trap). Update "Last reviewed" at the top. If the entry changes nothing here
  (a routine episode batch, for example), leave this file alone.
- Fix a line in section 13 when its gap is closed, and add one when you find a new gap.
- A Claude Code hook (`.claude/hooks/behavior-doc-reminder.sh`, set in
  `.claude/settings.json`) reminds the agent of this rule after any edit to
  `docs/change-log/`, and again at `git commit` when the change log is staged without this file.
