# Plan: 99 Names of Allah playlist

Written 2026-12-09, reviewed twice the same day against the current scripts,
the workflow and the official YouTube quota documentation. Status: plan only,
nothing implemented yet.

## Goal

A second playlist, one video per name: the name in Arabic, its transliteration
and English rendering, an ayah where it occurs with its recitation and
translation, and the sources. 99 videos, **3 uploads a day, finished in 33
days**, same look as the tafseer videos. The tafseer pipeline keeps running
exactly as it does today.

## YouTube API quota (checked 2026-12-09)

The official quota page now gives every project three separate daily buckets:
100 `search.list` calls, **100 `videos.insert` calls**, and 10,000 units for
all other endpoints. An upload costs 1 call from its own bucket, and
`playlistItems.insert` costs 50 units from the 10,000 pool. Token refresh is
not a YouTube API call.

| Per day | videos.insert calls (of 100) | units (of 10,000) |
|---|---|---|
| Tafseer, 5 uploads | 5 | 250 |
| Names, 3 uploads | 3 | 150 |
| Total | 8 | 400 |

So 3 names a day fits from day one with no quota request, and a manual re-run
costs 1 call and 50 units. (An earlier draft of this plan used the old 1600
units per upload and called this a blocker. That number is no longer what the
documentation says.)

**Verify once before step 9:** open Google Cloud, APIs and Services, YouTube
Data API v3, Quotas, and confirm the project shows the separate
"videos.insert per day" quota. If the project still shows only the single
10,000 unit quota with uploads charged at 1600, then only 1 names upload a day
fits (5 + 1 uploads = 9900 units) and a quota extension must be requested
through the YouTube API Services form before enabling the other two crons.

Separate from the API: YouTube caps uploads per channel per day (the API
error is `uploadLimitExceeded`). The channel must be phone-verified. 8 a day
is normal for a verified channel; if the error ever appears, the only fix is
fewer uploads a day. Using a second Google Cloud project to get more quota is
forbidden by the YouTube API Services Developer Policies, so it is not a
fallback.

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
  lost, the state pointer only advances after a success, but that episode would
  slip to its next slot). The names save step also runs
  `git pull --rebase origin main` before `git push`, which guards against a
  person pushing new episodes while a run is in progress.
- **GitHub Actions minutes.** About 90 more runs a month of 3 to 5 minutes.
  Free on a public repo, inside the 2000 minute private allowance.
- **OAuth client and refresh token.** Reused as is; no new scope is needed
  (`youtube.force-ssl` already covers playlists).

## Channel rules applied to this playlist

README rule 1 says explanations come only from named tafsir and nothing on
screen is the channel's own opinion. A names video must follow the same rule,
which decides what phase one may show:

- **Allowed without a tafsir source:** the name itself, its transliteration,
  and a short English rendering of the name (for example "The Most Merciful").
  The rendering is a translation, so it falls under rule 5 and is labelled in
  the description as the channel's translation of the name, not an
  explanation.
- **Not allowed in phase one:** any sentence explaining what the name means
  or implies, in either language. That is an explanation and needs a named
  source with a verbatim excerpt. It is phase two: one line per name quoted
  from al-Sa'di or Ibn Kathir on the cited ayah, checked with the same
  `find_verbatim` logic as `make_episodes.py`. Phase two can be added name by
  name later without changing the renderer, by adding an optional
  `explanation` block with its source and excerpt.
- **The list itself is a source and is graded.** The order and membership of
  the 99 follow the narration in Jami' at-Tirmidhi 3507 (sunnah.com
  `tirmidhi:3507`), which lists the names one by one. sunnah.com shows it as
  graded weak (da'if) by Darussalam, because the enumeration is considered an
  insertion by a narrator; the hadith that Allah has ninety-nine names without
  the list is in al-Bukhari and Muslim. The sources slide and the description
  say exactly that, and say that the names themselves are from the Quran and
  authentic Sunnah. Nothing on screen claims the list is authoritative.
- **Every verse is shown as what it is.** `ayah_note` tells the viewer
  whether the name appears in the verse verbatim, only as a verb or related
  form, or not in the Quran at all (then a hadith is shown instead).
- **Rule 6:** a qualified person reviews `names/list.json` before any upload.

## Data

### `names/list.json` (hand-curated, committed, reviewed once)

One entry per name, in the order of the common list of 99:

```json
{"n": 1, "name_ar": "الرَّحْمَنُ", "translit": "Ar-Rahman",
 "rendering_en": "The Most Merciful",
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
  `{"collection": "Sahih Muslim", "number": "771", "grade": "Sahih", "text_ar": "...", "text_en": "...", "url": "https://sunnah.com/muslim:771"}`.
  Expected to be a handful of names (Al-Muqaddim, Al-Mu'akhkhir, Al-Mani',
  As-Sabur, Ar-Rashid are the likely ones); the reviewer decides each, and
  `text_ar` must be the verbatim text from the cited page.
- `rendering_en` is under 6 words. There is no Arabic gloss: the name is
  already Arabic and any Arabic sentence about it would be an explanation.

### `names/NNN.json` (generated)

```json
{
  "id": 1, "name_ar": "الرَّحْمَنُ", "translit": "Ar-Rahman",
  "rendering_en": "The Most Merciful",
  "ayahs": "1:3", "ayah_note": "name", "hadith_ref": null,
  "surah": 1, "surah_name_ar": "الفاتحة", "surah_name_en": "Al-Fatihah",
  "ayah_text_ar": "...",
  "ayah_text_source": "Quran Foundation API v4, quran/verses/uthmani, verse_key 1:3, retrieved 2026-12-09.",
  "translation_en": "...", "translation_edition": "Saheeh International",
  "translation_translator": "Saheeh International",
  "list_source": {"name": "Jami' at-Tirmidhi 3507", "grade": "Da'if (Darussalam)", "url": "https://sunnah.com/tirmidhi:3507"},
  "explanation": null,
  "title_ar": "الرحمن | أسماء الله الحسنى (1)",
  "title_en": "Ar-Rahman, The Most Merciful | 99 Names of Allah (1)"
}
```

For a `hadith` entry the verse fields are null and `hadith_ref` is filled.
`explanation` stays null in phase one; phase two fills it with
`{"ar": ..., "en": ..., "source": {...same shape as a tafseer source...}}`.

## Scripts

### `scripts/make_names.py`

`python scripts/make_names.py build [FIRST LAST]`. Imports `get`,
`strip_html` and `TRANSLATION_ID` from `make_episodes.py` (importing it only
defines things; `main` is guarded). For each entry with a verse: fetches the
Uthmani text, chapter names and the Saheeh International translation (the same
three calls as `fetch_ayah`, without the tafsir calls), writes
`names/NNN.json`, runs `check_names.check` on it and deletes the file on
failure. Idempotent. About 300 API calls for the full list; fine with the
existing User-Agent.

### `scripts/check_names.py`

The gate for the workflow. Fails if:

- a required field is empty (`id`, `name_ar`, `translit`, `rendering_en`,
  `title_ar`, `title_en`, `list_source` with its three fields, `ayah_note`);
- `ayah_note` is not one of `name`, `verb`, `hadith`;
- `ayah_note` is `name` or `verb` and `ayahs` does not match
  `^\d{1,3}:\d{1,3}$`, or `ayah_text_ar` is empty;
- `ayah_note` is `hadith` and any `hadith_ref` field is empty or its url is not
  https;
- `translation_en` is present without `translation_edition` and
  `translation_translator`;
- `explanation` is present without `ar`, `en` and a complete source (same
  fields as `check_sources.SOURCE_FIELDS`);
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
import time and otherwise only defines functions, so it has no side effects
beyond what the renderer needs anyway (the workflow installs the same fonts).
The ffmpeg assembly is copied from `render.main`, not refactored out of it, so
that file stays untouched.

Slides, 1920x1080 landscape (YouTube never treats landscape as a Short):

1. Title, 4 s: the number, the name in Arabic (gold, about 160 px, with its
   tashkeel), transliteration, English rendering, and
   "أسماء الله الحسنى / 99 Names of Allah".
2. Where it occurs, 5 s: one line in Arabic and English saying the name
   appears in the verse, appears as a verb or related form in the verse, or
   is reported in a hadith. With phase two, the sourced explanation line
   goes on this slide and the duration becomes `duration_for(ar, en)`.
3. Ayah, recitation length plus 1.5 s: `slide_ayah(ep)` unchanged, since the
   file carries the same fields. For a `hadith` entry this slide instead shows
   `text_ar`, `text_en`, collection, number and grade, for
   `duration_for(text_ar, text_en)`.
4. Sources, 7 s: the list source with its grade, the quran.com or sunnah.com
   link, the Quran Foundation credit in both languages, the recitation credit,
   and "The English rendering of the name is the channel's translation".

Audio: for a verse entry, the recitation starts on the ayah slide and loops
with a 1 s pause to the end with a fade, the same filter as `render.py`. For
a `hadith` entry there is no recitation; the renderer uses
`-f lavfi -i anullsrc=r=44100:cl=stereo` with `-shortest` so the MP4 still
has an audio track (a missing track trips some players).

Output `out/name_001.mp4` and `out/name_001_metadata.txt` (title on line 1,
description after; the format `upload_youtube.py` already reads). The
description holds: both titles, the name, transliteration and rendering, the
verse or hadith text with its reference, a `https://quran.com/S/A` or
sunnah.com link, the list source with its grade and the note that scholars
differ on the enumeration, the translation note, both credits, and
`#Quran #NamesOfAllah #AsmaUlHusna`. **The renderer fails if the description
is over 4500 bytes**, because `upload_youtube.py` would otherwise cut it
silently at 4900 bytes and the hashtags and credits are at the end.

## Workflow `.github/workflows/names.yml`

A copy of `render.yml` with these differences:

- `name: Render and upload 99 Names episode`.
- Schedule, all at least 90 minutes from the tafseer crons (06, 09, 12, 15,
  18 UTC):
  ```yaml
  schedule:
    - cron: "30 7 * * *"    # 10:30 AM Riyadh
    - cron: "30 10 * * *"   # 1:30 PM Riyadh
    - cron: "30 13 * * *"   # 4:30 PM Riyadh
  ```
  plus `workflow_dispatch` with an optional `name_number` input.
- `env`: `YOUTUBE_PRIVACY`, `UPLOAD_TO_YOUTUBE: "false"` at first, the new
  `YOUTUBE_PLAYLIST_ID`, `UPLOADED_FILE: state/names_uploaded.txt`,
  `YOUTUBE_TAGS: "Quran,Names of Allah,Asma ul Husna"`.
- `concurrency.group: tafseer-daily` (shared on purpose, see above).
- Pick step reads `state/names_next.txt` and `names/%03d.json`. **On a
  scheduled run with a number above 99 it prints a notice and sets
  `done=true` instead of failing.** A manual run with a bad `name_number`
  still fails, and within 1 to 99 a missing file still fails, as in
  `render.yml`. Every later step adds the condition to what it already has:
  `if: steps.pick.outputs.done != 'true'` on check, render and artifact;
  `if: env.UPLOAD_TO_YOUTUBE == 'true' && steps.pick.outputs.done != 'true'`
  on upload; `if: success() && steps.pick.outputs.done != 'true'` on save
  state.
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
rollback at any point is deleting the new files (and reverting the two lines
in `upload_youtube.py`).

1. Draft `names/list.json` (99 entries with the verse mapping, `ayah_note`
   for each, and the `hadith` entries with verbatim text from sunnah.com),
   then have it reviewed by a qualified person.
2. `scripts/check_names.py` and `tests/fails_names.json`; confirm the fixture
   fails and a hand-made good file passes.
3. `scripts/make_names.py`; build `names/001.json` to `names/099.json`; run
   `python scripts/check_names.py --verify-text names/*.json`.
4. `scripts/render_names.py`; render names 1, 5 and one `hadith` entry
   locally; look at every frame PNG and play the MP4s. Check the longest
   verse in the list fits the ayah slide, and that the description byte check
   passes for the longest hadith entry.
5. The two lines in `upload_youtube.py`. Verify with `DRY_RUN=1` that the
   default path and tags are unchanged and that the overrides work.
6. Create the YouTube playlist by hand, ordering "Date added (oldest)" so name
   1 stays first, copy its id.
7. Add `names.yml` with `UPLOAD_TO_YOUTUBE: "false"`, `state/names_next.txt`
   holding `1`, an empty `state/names_uploaded.txt`. Run it by hand, download
   the artifact, check the video. Then wait for the next scheduled tafseer run
   and confirm it still succeeds.
8. Check the Quotas page as described in the quota section.
9. `YOUTUBE_PRIVACY: "private"`, `UPLOAD_TO_YOUTUBE: "true"`, one manual run.
   Confirm the video is in the new playlist, `state/names_uploaded.txt` has one
   line, `state/uploaded.txt` did not change, and the Quotas page shows 1
   upload call and 50 units for it.
10. Flip to `public`. The three daily crons run; 99 names take 33 days.
11. README section and change-log entry (and a second entry when the schedule
    is removed after name 99).

## Verification checklist (before step 10)

- `python scripts/check_sources.py episodes/001.json` and
  `python scripts/render.py episodes/001.json out` still pass, unchanged.
- `python scripts/check_sources.py tests/fails_one_source.json` still fails.
- `git diff --stat` shows only the files listed in this plan.
- The first scheduled tafseer run after step 9 succeeded and appended to
  `state/uploaded.txt` as before.
- Every `names/NNN.json` passed `check_names.py --verify-text`.
- The three names crons and the five tafseer crons are at least 90 minutes
  apart.
- The Quotas page shows the separate upload bucket (step 8).

## Review findings folded into this version

First review (against the code):

1. The names file used `ayah` while `fetch_recitation` and `slide_ayah` read
   `ayahs`. Field renamed so both are reused unchanged.
2. The `hadith` case had no audio plan and `render.py`'s ffmpeg command
   requires an audio input. Now `anullsrc`.
3. After name 99 the pick step would fail every day. Now a graceful `done`
   output and a step to remove the schedule.
4. Titles over 100 characters would be truncated silently by the upload
   script. Now a check.
5. Uploads carried the fixed "Tafsir" tag. Now an optional env var with the
   old default.
6. `hadith_ref` had no defined shape and no failing fixture. Both added.

Second review (against the channel rules, the workflow and the official docs):

7. The quota section was built on the old cost model (1600 units per upload)
   and wrongly made 3 a day a blocker. The current documentation gives
   uploads a separate bucket of 100 calls a day. Corrected, with a one-time
   check in the console because the project's own Quotas page is the truth.
8. The meaning glosses in both languages were the channel's own explanations,
   which README rule 1 forbids. Phase one now shows only a labelled English
   rendering of the name; explanations need a sourced quote (phase two).
9. The list source (Tirmidhi 3507) is graded weak by Darussalam and the plan
   did not say so. The grade and the scholarly note are now on the sources
   slide and in every description.
10. The `done` condition would have replaced the existing `if:` conditions on
    the upload and save steps instead of combining with them. Spelled out.
11. A manual run with a number above 99 would have been reported as "done"
    instead of failing. Limited to scheduled runs.
12. Descriptions over the YouTube limit would be cut silently by the upload
    script, losing the credits at the end. The renderer now fails first.
13. The playlist ordering was unspecified; the tafseer playlist is oldest
    first and the names one must be too.

## Traps to write into the change log when done

- `render_names.py` depends on helper names in `render.py`; renaming one
  breaks the names renderer, and the local render in step 4 is the check.
- The `done` output in the pick step is what stops red runs after name 99;
  removing it brings them back.
- Phase two explanation lines must pass the same verbatim check as tafseer
  lines; a line without an excerpt is a rule 1 violation even if it is true.

## Open decisions for the owner

- Confirm the common al-Tirmidhi list, shown with its grade, is the list you
  want (the alternative is a list compiled from Quran and authentic Sunnah
  only, such as Ibn Uthaymin's, which is less searched but has no weak
  narration behind it).
- Whether phase two (one sourced explanation line per name) is wanted, and
  if so whether to write all 99 first or add them over time.
- The new playlist name, and whether 10:30 AM, 1:30 PM and 4:30 PM Riyadh are
  the wanted slots.
