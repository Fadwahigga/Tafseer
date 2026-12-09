# Plan: 99 Names of Allah playlist

Written 2026-12-09, reviewed the same day against the current scripts and
workflow. Status: plan only, nothing implemented yet.

## Goal

A second playlist, one video per name: the name in Arabic, its transliteration
and meaning, an ayah where it occurs with its recitation and translation, and
the sources. 99 videos, **3 uploads a day, finished in 33 days**, same look as
the tafseer videos. The tafseer pipeline keeps running exactly as it does today.

## Blocker to clear first: YouTube API quota

This is the one thing that can break the tafseer workflow, so it comes first.

- Default quota is 10,000 units per project per day (the day resets at midnight
  Pacific, 10 or 11 AM Riyadh). `videos.insert` costs 1600 units,
  `playlistItems.insert` 50. Each upload therefore costs 1650.
- Today: 5 tafseer uploads = 8250 units. With 3 names uploads: 8 x 1650 =
  13,200. That is over the limit, and once the quota is gone every later
  upload that day fails with `quotaExceeded`, including tafseer uploads.
- Using a second Google Cloud project to get a second quota is not allowed by
  the YouTube API Services Developer Policies (quota circumvention), so that
  route is out.
- **Action:** request a quota increase through the YouTube API quota extension
  form in Google Cloud (APIs and Services, YouTube Data API v3, Quotas, edit
  the per-day limit; Google sends the compliance form). Ask for at least
  20,000 units per day: 8 uploads = 13,200, plus headroom for a manual re-run
  and for the per-video `thumbnails.set` if ever added. State the use: a
  non-commercial educational channel uploading 8 videos a day with its own
  content. Approval usually takes several business days and is not guaranteed.
- **Until approved:** the names workflow runs **once a day** (9900 units with
  tafseer, which fits). The cron block in `names.yml` has the three lines
  ready with two commented out; switching to 3 a day is uncommenting them
  after the increase is confirmed in the Quotas page. No manual re-run on a
  day the schedule already uploaded, for either workflow, during this period.
- Channel upload limit: YouTube also caps uploads per channel per day (the
  API error is `uploadLimitExceeded`). The channel must be phone-verified; if
  the error ever appears, the only fix is fewer uploads a day.

## Isolation rule

Every new thing gets its own file, folder, state file and workflow.

| Concern | Tafseer (unchanged) | Names (new) |
|---|---|---|
| Episode data | `episodes/NNN.json` | `names/NNN.json` |
| Hand-curated list | `drafts/S_A.lines.json` (ignored by git) | `names/list.json` (committed) |
| Generator | `scripts/make_episodes.py` | `scripts/make_names.py` |
| Gate check | `scripts/check_sources.py` | `scripts/check_names.py` |
| Renderer | `scripts/render.py` | `scripts/render_names.py` (imports helpers from `render.py`) |
| Output files | `out/episode_NNN.mp4` | `out/name_NNN.mp4` |
| Next pointer | `state/next_episode.txt` | `state/names_next.txt` |
| Uploaded list | `state/uploaded.txt` | `state/names_uploaded.txt` |
| Workflow | `.github/workflows/render.yml` | `.github/workflows/names.yml` |
| Playlist | `YOUTUBE_PLAYLIST_ID` in render.yml | a new playlist id in names.yml |
| Failing fixture | `tests/fails_one_source.json` | `tests/fails_names.json` |

## Existing files touched

1. `scripts/upload_youtube.py`, two backward compatible lines.
   - `UPLOADED_FILE = os.environ.get("UPLOADED_FILE", "state/uploaded.txt")`.
     The tafseer workflow does not set the variable, so it keeps writing
     `state/uploaded.txt`. The names workflow sets `state/names_uploaded.txt`.
     Why: the dedupe key is the bare episode number, so name 1 and tafseer
     episode 1 would collide in one file and the names upload would be skipped.
   - Tags: `os.environ.get("YOUTUBE_TAGS", "Quran,Tafsir").split(",")` in
     place of the fixed `["Quran", "Tafsir"]`, so names videos are not tagged
     "Tafsir". Default unchanged.
   - Rejected alternative: passing `names-1` as the episode argument and
     sharing `state/uploaded.txt` with no code change. The mixed file is a
     long-term trap for anyone reading it.
2. `README.md` and `docs/change-log/2026-12.md`: a section and an entry, once
   the work is done and verified.

Nothing in `scripts/render.py`, `scripts/make_episodes.py`,
`scripts/check_sources.py` or `.github/workflows/render.yml` changes.

## Other shared resources, and how they are kept safe

- **Both workflows commit to `main`.** `names.yml` uses the same concurrency
  group as `render.yml` (`tafseer-daily`, `cancel-in-progress: false`), so
  GitHub never runs the two at the same time and two pushes cannot collide.
  Its crons sit at least 90 minutes from every tafseer cron, because GitHub
  often starts scheduled runs 10 to 30 minutes late and a group holds only one
  pending run (a third arrival cancels the older pending one; nothing would be
  lost, the state pointer only advances after a success, but the episode would
  slip to the next slot). The names save step also runs
  `git pull --rebase origin main` before `git push` as a second guard.
- **GitHub Actions minutes.** About 90 more runs a month of 3 to 5 minutes.
  Free on a public repo, inside the 2000 minute private allowance.
- **OAuth client and refresh token.** Reused as is; no new scope is needed
  (`youtube.force-ssl` already covers playlists).

## Data

### `names/list.json` (hand-curated, committed, reviewed once)

One entry per name, in the order of the common list of 99:

```json
{"n": 1, "name_ar": "الرَّحْمَنُ", "translit": "Ar-Rahman",
 "meaning_en": "The Most Merciful", "meaning_ar": "ذو الرحمة الواسعة",
 "ayahs": "1:3", "ayah_note": "name", "hadith_ref": null}
```

- `ayahs` is a single verse in the `S:A` form the existing `fetch_recitation`
  and `slide_ayah` already accept. The field keeps the tafseer name on purpose
  so both helpers are called unchanged.
- `ayah_note` is `name` when the name appears verbatim in the verse, `verb`
  when only the attribute appears as a verb or related form (for example
  Al-Mu'izz and Al-Mudhill in 3:26, Al-Khafid and Ar-Rafi' in 56:3, Al-Baqi in
  55:27), or `hadith` when the name is in neither form in the Quran. Then
  `ayahs` is null and `hadith_ref` is required:
  `{"collection": "Sahih Muslim", "number": "771", "text_ar": "...", "text_en": "...", "url": "https://sunnah.com/muslim:771"}`.
  Expected to be a handful of names (Al-Muqaddim, Al-Mu'akhkhir, Al-Mani',
  As-Sabur, Ar-Rashid are the likely ones); the reviewer decides each.
- `meaning_en` and `meaning_ar` are short glosses (under 12 words).
- `list_source`: the list follows the narration of Jami' at-Tirmidhi 3507.
  Every description states that scholars differ on the enumeration and that
  the names themselves are from Quran and Sunnah.
- A qualified person reviews the whole file before any upload, the same rule
  as the tafseer batches (README rule 6).
- Optional phase two, not needed to ship: one sourced explanation line per
  name quoted from al-Sa'di or Ibn Kathir on the cited ayah, verified with the
  same `find_verbatim` check as `make_episodes.py`.

### `names/NNN.json` (generated)

```json
{
  "id": 1, "name_ar": "الرَّحْمَنُ", "translit": "Ar-Rahman",
  "meaning_en": "The Most Merciful", "meaning_ar": "ذو الرحمة الواسعة",
  "ayahs": "1:3", "ayah_note": "name", "hadith_ref": null,
  "surah": 1, "surah_name_ar": "الفاتحة", "surah_name_en": "Al-Fatihah",
  "ayah_text_ar": "...",
  "ayah_text_source": "Quran Foundation API v4, quran/verses/uthmani, verse_key 1:3, retrieved 2026-12-09.",
  "translation_en": "...", "translation_edition": "Saheeh International",
  "translation_translator": "Saheeh International",
  "list_source": "Jami' at-Tirmidhi 3507",
  "title_ar": "الرحمن | أسماء الله الحسنى (1)",
  "title_en": "Ar-Rahman, The Most Merciful | 99 Names of Allah (1)"
}
```

For a `hadith` entry the verse fields are null and `hadith_ref` is filled.

## Scripts

### `scripts/make_names.py`

`python scripts/make_names.py build [FIRST LAST]`. Imports `get`,
`strip_html` and `TRANSLATION_ID` from `make_episodes.py` (importing it only
defines things; `main` is guarded). For each entry with a verse: fetches the
Uthmani text, chapter names and the Saheeh International translation (same
three calls as `fetch_ayah`, without the tafsir calls), writes `names/NNN.json`,
runs `check_names.check` on it and deletes the file on failure. Idempotent.
About 300 API calls for the full list; fine with the existing User-Agent.

### `scripts/check_names.py`

The gate for the workflow. Fails if:

- a required field is empty (`id`, `name_ar`, `translit`, `meaning_en`,
  `meaning_ar`, `title_ar`, `title_en`, `list_source`, `ayah_note`);
- `ayah_note` is not one of `name`, `verb`, `hadith`;
- `ayah_note` is `name` or `verb` and `ayahs` does not match
  `^\d{1,3}:\d{1,3}$`, or `ayah_text_ar` is empty;
- `ayah_note` is `hadith` and any `hadith_ref` field is empty or the url is not
  https;
- `translation_en` is present without `translation_edition` and
  `translation_translator`;
- `id` does not match the file name;
- `title_ar + " | " + title_en` is longer than 100 characters (the upload
  script would otherwise truncate it with "...").

`--verify-text` re-fetches each verse from the API and fails if `ayah_text_ar`
differs. Run once over all 99 before going public (README open item: compare
the ayah text to the official text).

`tests/fails_names.json`: an entry with `ayah_note: hadith` and an empty
`hadith_ref`, which must fail. Added to the README test note.

### `scripts/render_names.py`

`python scripts/render_names.py names/001.json out/`. Imports from
`render.py`: `W`, `H`, `BG`, `GOLD`, `WHITE`, `MUTED`, `AR_FONT`, `EN_FONT`,
`font`, `wrap_arabic`, `draw_ar`, `draw_en`, `new_frame`, `slide_ayah`,
`duration_for`, `fetch_recitation`, `CREDIT_EN`, `CREDIT_AR`,
`RECITATION_CREDIT_EN`, `TITLE_SEC`. Importing `render.py` picks the fonts at
import time and otherwise only defines functions, so there are no side
effects beyond what the renderer needs anyway. The ffmpeg assembly is copied
from `render.main`, not refactored out of it, so that file stays untouched.

Slides, 1920x1080 landscape (YouTube never treats landscape as a Short):

1. Title, 4 s: the number, the name in Arabic (gold, about 160 px, with its
   tashkeel), transliteration, English meaning, and
   "أسماء الله الحسنى / 99 Names of Allah".
2. Meaning, `duration_for(meaning_ar, meaning_en)`: `meaning_ar`, `meaning_en`,
   and one line saying whether the name appears in the verse, as a verb, or
   in a hadith.
3. Ayah, recitation length plus 1.5 s: `slide_ayah(ep)` unchanged, since the
   file carries the same fields. For a `hadith` entry this slide instead shows
   `text_ar`, `text_en` and the reference, for `duration_for(text_ar, text_en)`.
4. Sources, 7 s: `list_source`, the quran.com or sunnah.com link, the Quran
   Foundation credit in both languages, the recitation credit.

Audio: for a verse entry, the recitation starts on the ayah slide and loops
with a 1 s pause to the end with a fade, the same filter as `render.py`. For
a `hadith` entry there is no recitation; the renderer uses ffmpeg
`anullsrc` as the audio input so the MP4 still has an audio track (YouTube
handles silent tracks fine, and a missing track trips some players).

Output `out/name_001.mp4` and `out/name_001_metadata.txt` (title on line 1,
description after; the format `upload_youtube.py` already reads). The
description holds: both titles, the name, meaning in both languages, the
verse or hadith text, a `https://quran.com/S/A` or sunnah.com link, the list
source and the scholarly note, both credits, and
`#Quran #NamesOfAllah #AsmaUlHusna`.

## Workflow `.github/workflows/names.yml`

A copy of `render.yml` with these differences:

- `name: Render and upload 99 Names episode`.
- Schedule, all at least 90 minutes from the tafseer crons (06, 09, 12, 15,
  18 UTC):
  ```yaml
  schedule:
    - cron: "30 7 * * *"    # 10:30 AM Riyadh
    # Enable these two only after the quota increase is approved (see docs/plans):
    # - cron: "30 10 * * *" # 1:30 PM Riyadh
    # - cron: "30 13 * * *" # 4:30 PM Riyadh
  ```
  plus `workflow_dispatch` with an optional `name_number` input.
- `env`: `YOUTUBE_PRIVACY`, `UPLOAD_TO_YOUTUBE: "false"` at first, the new
  `YOUTUBE_PLAYLIST_ID`, `UPLOADED_FILE: state/names_uploaded.txt`,
  `YOUTUBE_TAGS: "Quran,Names of Allah,Asma ul Husna"`.
- `concurrency.group: tafseer-daily` (shared on purpose, see above).
- Pick step reads `state/names_next.txt` and `names/%03d.json`. **When the
  number is above 99 it prints a notice and sets `done=true` instead of
  failing**, and every later step has `if: steps.pick.outputs.done != 'true'`,
  so the schedule does not produce red runs after the last name. Within 1 to
  99 a missing file still fails, as in `render.yml`.
- Gate: `python scripts/check_names.py <file>`.
- Render: `python scripts/render_names.py <file> out`.
- Artifact `name-N`, paths `out/name_*.mp4` and `out/name_*_metadata.txt`.
- Upload: the same script with `out/name_NNN.mp4`,
  `out/name_NNN_metadata.txt`, `N`.
- Save state: writes `state/names_next.txt` on scheduled runs, `git add state/`,
  `git pull --rebase origin main`, `git push`.

After name 99 is uploaded: remove the `schedule` block (keep
`workflow_dispatch` for re-renders) and write the closing change-log entry.

## Order of work

Each step is inert until step 9, so the tafseer pipeline is never at risk and
rollback at any point is deleting the new files.

1. Submit the quota increase request (it runs in parallel with everything
   below).
2. Draft `names/list.json` (99 entries with the verse mapping and the
   `hadith` entries), then have it reviewed by a qualified person.
3. `scripts/check_names.py` and `tests/fails_names.json`; confirm the fixture
   fails and a hand-made good file passes.
4. `scripts/make_names.py`; build `names/001.json` to `names/099.json`; run
   `python scripts/check_names.py --verify-text names/*.json`.
5. `scripts/render_names.py`; render names 1, 5 and one `hadith` entry
   locally; look at every frame PNG and play the MP4s. Check the longest
   verse in the list fits the ayah slide.
6. The two lines in `upload_youtube.py`. Verify with `DRY_RUN=1` that the
   default path and tags are unchanged and that the overrides work.
7. Create the YouTube playlist by hand, copy its id.
8. Add `names.yml` with `UPLOAD_TO_YOUTUBE: "false"`, `state/names_next.txt`
   holding `1`, an empty `state/names_uploaded.txt`. Run it by hand, download
   the artifact, check the video. Then wait for the next scheduled tafseer run
   and confirm it still succeeds.
9. `YOUTUBE_PRIVACY: "private"`, `UPLOAD_TO_YOUTUBE: "true"`, one manual run.
   Confirm the video is in the new playlist, `state/names_uploaded.txt` has one
   line, `state/uploaded.txt` did not change, and the Quotas page shows the
   expected usage.
10. Flip to `public`. The single daily cron runs.
11. When the quota increase is approved, uncomment the two extra crons. From
    then on 3 a day; the remaining names finish in about a month.
12. README section and change-log entry (and a second entry when the schedule
    is removed after name 99).

## Verification checklist (before step 10)

- `python scripts/check_sources.py episodes/001.json` and
  `python scripts/render.py episodes/001.json out` still pass, unchanged.
- `python scripts/check_sources.py tests/fails_one_source.json` still fails.
- `git diff --stat` shows only the files listed in this plan.
- The first scheduled tafseer run after step 9 succeeded and appended to
  `state/uploaded.txt` as before.
- Every `names/NNN.json` passed `check_names.py --verify-text`.
- The three `names` crons and the five tafseer crons are at least 90 minutes
  apart.

## Review findings folded into this version

Gaps found when the first draft was checked against the code:

1. 3 uploads a day exceeds the default quota with the tafseer uploads and
   would break them. Now a blocker section, a 1-a-day start and a quota
   request.
2. The names file used `ayah` while `fetch_recitation` and `slide_ayah` read
   `ayahs`. Field renamed so both are reused unchanged.
3. The `hadith` case had no audio plan and `render.py`'s ffmpeg command
   requires an audio input. Now `anullsrc`.
4. After name 99 the pick step would fail every day. Now a graceful `done`
   output and a step to remove the schedule.
5. Titles over 100 characters would be truncated silently by the upload
   script. Now a check.
6. Uploads carried the fixed "Tafsir" tag. Now an optional env var with the
   old default.
7. `hadith_ref` had no defined shape and no failing fixture. Both added.

## Traps to write into the change log when done

- A manual re-run that uploads on a day the schedules already used their
  uploads exceeds the quota and fails the later tafseer uploads of that
  Pacific day.
- `render_names.py` depends on helper names in `render.py`; renaming one
  breaks the names renderer, and the local render in step 5 is the check.
- The `done` output in the pick step is what stops red runs after name 99;
  removing it brings them back.

## Open decisions for the owner

- Which list of 99 to follow (recommendation: the common al-Tirmidhi list,
  with the scholarly note in every description).
- Whether phase two (one sourced tafsir line per name) is wanted at all.
- The new playlist name, and whether 10:30 AM, 1:30 PM and 4:30 PM Riyadh are
  the wanted slots.
