# Plan: 99 Names of Allah playlist

Written 2026-12-09, reviewed five times the same day against the current scripts,
the workflow and the official YouTube quota documentation. Status: plan only,
nothing implemented yet.

## Goal

A second playlist, one video per name: the name in Arabic, its transliteration
and English rendering, one explanation line quoted from a named tafsir, an
ayah where it occurs with its recitation and translation, and the sources. 99 videos, **3 uploads a day, finished in 33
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
   the work is done and verified. The README section must say which of the
   six episode rules apply to a names video: rules 1, 5 and 6 always; rules 2
   to 4 (two tafsirs, source ids, verbatim excerpts) apply to the
   `explanation` block, with one source as the minimum instead of two, and
   are enforced by `check_names.py`, not `check_sources.py`.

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

## Decisions taken (2026-12-09)

- **List:** the common al-Tirmidhi list, shown with its grade and the note
  that scholars differ on the enumeration.
- **Explanation line:** every video carries one sourced explanation line,
  written and verified for all 99 before the first upload. There is no
  "phase two"; the block is required.
- **Schedule:** 10:30 AM, 1:30 PM and 4:30 PM Riyadh.
- **Sound:** no music. The name is pronounced by a human recording made once
  for all 99 (see "Audio"); the verse keeps the Alafasy recitation.
- Still open: the playlist name; who records the names; whether the name
  clip plays once or twice on the title slide.

## Status

- 2026-12-09: step 1 drafted. `names/list.json` holds all 99 entries with
  their verse mapping, English rendering and explanation line, and every quote
  verified verbatim against the API text (89 from al-Sa'di, 11 from
  al-Muyassar, none needed Ibn Kathir). `docs/plans/99-names-review.md` is
  the human-readable version for the qualified reviewer, with the points to
  decide listed at the top. Not yet reviewed, not yet committed.

## Channel rules applied to this playlist

README rule 1 says explanations come only from named tafsir and nothing on
screen is the channel's own opinion. A names video follows the same rule:

- **Allowed without a tafsir source:** the name itself, its transliteration,
  and a short English rendering of the name (for example "The Most Merciful").
  The rendering is a translation, so it falls under rule 5 and is labelled in
  the description as the channel's translation of the name, not an
  explanation.
- **The explanation line is sourced like a tafseer summary line.** One short
  Arabic and English pair per name, condensed from al-Sa'di (Arabic) or Ibn
  Kathir abridged (English) on a verse where the name or attribute occurs,
  with al-Muyassar as fallback, each naming its `source_ids` and quoting the
  exact passage it relies on. `make_names.py` verifies every quote verbatim
  with the same `find_verbatim` logic as `make_episodes.py` and stores the
  verified span as the excerpt. One source is the minimum (rule 2's "two
  tafsirs" is for a full tafseer episode; the README section says this), two
  are welcome. Anything in the line that is not in the quoted passage is a
  rule 1 violation.
- **The list itself is a source and is graded.** The order and membership of
  the 99 follow the text of the narration in Jami' at-Tirmidhi 3507 (sunnah.com
  `tirmidhi:3507`), which lists the names one by one. In that text the first
  name is Allah and the list runs Al-Wahid, As-Samad with no Al-Ahad, so
  video 1 is "Allah" and video 99 is As-Sabur. Popular printed lists sometimes
  add Al-Ahad; this playlist does not. sunnah.com shows it as
  graded weak (da'if) by Darussalam, because the enumeration is considered an
  insertion by a narrator; the hadith that Allah has ninety-nine names without
  the list is in al-Bukhari (2736) and Muslim (2677); the reviewer confirms
  both numbers on sunnah.com. The sources slide and the description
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
{"list_source": {"name": "Jami' at-Tirmidhi 3507", "grade": "...", "url": "...", "note": "..."},
 "names": [
  {"n": 2, "name_ar": "الرحمن", "translit": "Ar-Rahman",
   "rendering_en": "The Most Merciful",
   "ayahs": "59:22", "ayah_note": "name", "hadith_ref": null,
   "explanation": {
     "ar": "الرحمن: ذو الرحمة العامة التي وسعت كل شيء ووصلت إلى كل حي.",
     "en": "Ar-Rahman: the One whose all-embracing mercy encompasses everything and reaches every living being.",
     "source_ids": ["saadi"],
     "quotes": [{"source_id": "saadi", "text": "exact passage from al-Sa'di on 59:22"}],
     "source_ayah": null},
   "review_flag": null}
 ]}
```

`review_flag` is a note for the reviewer on entries whose explanation comes
from a tafsir passage that does not name the name itself (five entries in the
draft). The generator copies it into nothing; it exists only for the review.
`name_ar` is the bare form used as the key and in titles; `name_ar_vocalised`
is the fully vowelled form copied from the Tirmidhi text itself (for example
الرَّحْمَنُ, with the nominative ending) and is what the title slide shows at
large size. The reviewer may prefer the form without the final vowel; that is
a one-field change.

- `explanation` is the same shape as a line in `drafts/S_A.lines.json`, so the
  writing habit is the one already used for the tafseer episodes. Keep the
  Arabic line under about 30 words (the fixed-size layout trap from the
  change log). `source_ayah` is the verse whose tafsir is quoted; null means
  the entry's own `ayahs`. It is required for a `hadith` entry, which has no
  verse of its own: the reviewer picks a verse whose tafsir discusses the
  attribute (for example 59:23 or 7:180), so the quote can still be fetched
  and verified through the API.

- `ayahs` is a single verse in the `S:A` form the existing `fetch_recitation`
  and `slide_ayah` already accept. The field keeps the tafseer name on purpose
  so both helpers are called unchanged.
- `ayah_note` is `name` when the name appears verbatim in the verse, `verb`
  when only the attribute appears as a verb or related form (for example
  Al-Mu'izz and Al-Mudhill in 3:26, Al-Khafid and Ar-Rafi' in 56:3, Al-Baqi in
  55:27), or `hadith` when the name is in neither form in the Quran. Then
  `ayahs` is null and `hadith_ref` is required:
  `{"collection": "Sahih Muslim", "number": "771", "grade": "Sahih", "text_ar": "...", "text_en": "...", "url": "https://sunnah.com/muslim:771"}`.
  In the draft these are five: Al-Wajid, Ar-Rashid and As-Sabur (in no verse
  and in no hadith other than the Tirmidhi list itself, so their reference is
  Tirmidhi 3507), Al-Muqaddim (Bukhari 1120) and Al-Mani' (Bukhari 844).
  Al-Mu'akhkhir is `verb` on 14:42. The reviewer decides each, and `text_ar`
  must be the verbatim text from the cited page (the draft's excerpts were
  checked against the free hadith CDN text, which follows sunnah.com
  numbering).
- `rendering_en` is under 6 words. There is no Arabic gloss: the name is
  already Arabic and any Arabic sentence about it would be an explanation.
- `translit` follows one scheme for all 99: article joined with a hyphen
  (`Ar-Rahman`, `Al-Malik`), no diacritic marks, apostrophe for ayn and hamza
  (`Al-Mu'izz`). The reviewer checks consistency, not just correctness.
- `hadith_ref.text_ar` and `text_en` are the short verbatim passage that
  contains the name (one sentence, at most 40 Arabic words and 60 English
  words), not the whole hadith. Summary lines are laid out at a fixed size,
  and the change log records that about 30 Arabic words is where a line runs
  into the English block. The reviewer confirms the grade on sunnah.com, since
  this session could not open that site directly.
- Several names share a verse (59:23 and 59:24 carry many). The same `ayahs`
  may appear in many entries; `make_names.py` must not skip repeats the way
  `make_episodes.py` skips ayahs that already have an episode.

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
  "explanation": {"ar": "...", "en": "...", "source_ids": ["saadi"]},
  "sources": [{"id": "saadi", "name_ar": "تفسير السعدي", "name_en": "Tafsir al-Sa'di (Arabic)",
               "author": "Abd al-Rahman al-Sa'di", "url": "https://quran.com/1:3/tafsirs/ar-tafseer-al-saddi",
               "passage_ref": "...", "retrieved": "2026-12-09", "excerpt": "verified verbatim span"}],
  "translation_note": "...",
  "title_ar": "الرحمن | أسماء الله الحسنى (1)",
  "title_en": "Ar-Rahman, The Most Merciful | 99 Names of Allah (1)"
}
```

For a `hadith` entry the verse fields are null, `hadith_ref` is filled, and
`sources` point at the tafsir of `source_ayah`. `translation_note` is the
tafseer note plus the sentence that the English rendering of the name is the
channel's translation.

## Scripts

### `scripts/make_names.py`

Two subcommands, mirroring `make_episodes.py`. Imports `get`, `strip_html`,
`find_verbatim`, `TAFSIRS` and `TRANSLATION_ID` from `make_episodes.py`
(importing it only defines things; `main` is guarded). It does **not** call
`fetch_ayah`: that function exits unless two tafsirs have at least
`MIN_SOURCE_CHARS` of text, which is the tafseer rule, not the names rule
(one source is enough here). Instead `make_names.py` has its own
`fetch_tafsirs(key)` that requests all three entries of `TAFSIRS` for the
verse with the same 404 tolerance and returns whatever text exists.

`python scripts/make_names.py fetch [FIRST LAST]` writes `drafts/names_NN.json`
per entry with the verse text, translation, and the three tafsir texts of
`source_ayah` or `ayahs`, so the writer can read them and pick the passages to
quote. `drafts/` is already ignored by git.

`python scripts/make_names.py build [FIRST LAST]`: for each entry fetches the
Uthmani text, chapter names and the Saheeh International translation of
`ayahs` (for a `hadith` entry these stay null), fetches the tafsir texts of
`source_ayah` or `ayahs`, verifies every quote in `explanation` verbatim,
writes the verified spans as the source excerpts (same source shape as a
tafseer episode: `id`, `name_ar`, `name_en`, `author`, `url`, `passage_ref`,
`retrieved`, `excerpt`), writes `names/NNN.json`, runs `check_names.check` on
it and deletes the file on failure. A quote that is not found verbatim fails
that name with the quote text in the message, as `build_episode` does. Idempotent: when the fetched text equals the existing file's text,
the existing `retrieved` date is kept so a rebuild does not churn 99 files in
git. About 300 API calls for the full list; fine with the existing User-Agent.

### `scripts/check_names.py`

The gate for the workflow. Fails if:

- a required field is empty (`id`, `name_ar`, `translit`, `rendering_en`,
  `title_ar`, `title_en`, `list_source` with its three fields, `ayah_note`);
- `ayah_note` is not one of `name`, `verb`, `hadith`;
- `ayah_note` is `name` or `verb` and `ayahs` does not match
  `^\d{1,3}:\d{1,3}$`, or any of `ayah_text_ar`, `surah`, `surah_name_ar`,
  `surah_name_en` is empty (`slide_ayah` reads them);
- `ayah_note` is `hadith` and any `hadith_ref` field is empty, its url is not
  https, `text_ar` is over 40 words or `text_en` over 60;
- `translation_en` is present without `translation_edition` and
  `translation_translator`;
- `explanation` is missing, or lacks `ar`, `en` or `source_ids`, or `ar` is
  over 30 words or `en` over 50 (the explanation slide is laid out at a fixed
  size, like `slide_line`), or any source lacks a field of
  `check_sources.SOURCE_FIELDS`, or a `source_ids` entry has no matching
  source, or a source is listed but unused;
- `id` does not match the file name;
- `title_ar + " | " + title_en` is longer than 100 characters (the upload
  script would otherwise truncate it with "..."). The generator first tries
  `<name_ar> | أسماء الله الحسنى (N) | <translit>, <rendering> | 99 Names of
  Allah (N)` and, when that passes 100, drops the rendering; Malik al-Mulk and
  Dhul-Jalali wal-Ikram need the short form.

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

1. Title, name clip length plus 1 s: the number, `name_ar_vocalised` in gold
   at about 160 px, transliteration, English rendering, and
   "أسماء الله الحسنى / 99 Names of Allah", while the name clip plays.
2. Explanation, `duration_for(ar, en)`: the sourced line in Arabic and
   English with "Source: <name>" under it, laid out like `slide_line` in
   `render.py`, plus one short line saying the name appears in the verse,
   appears as a verb or related form in the verse, or is reported in a hadith.
3. Ayah, recitation length plus 1.5 s: `slide_ayah(ep)` unchanged, since the
   file carries the same fields. For a `hadith` entry this slide instead shows
   `text_ar`, `text_en`, collection, number and grade, for
   `duration_for(text_ar, text_en)`.
4. Sources, 7 s: the tafsir source(s) with author, the list source with its
   grade, the quran.com or sunnah.com link, the Quran Foundation credit in
   both languages, the recitation credit (omitted, on the slide and in the
   description, for a `hadith` entry that has no recitation), and "The
   English rendering of the name is the channel's translation".

Audio: see the "Audio" section. The recitation's `adelay` is the sum of the
durations of the slides before the ayah slide (title plus explanation), not
`TITLE_SEC`, because in this layout the ayah is the third slide, not the
second. For a `hadith` entry there is no recitation; after the name clip the
track is padded with silence to the video length (`apad`), so the MP4 still
has an audio track of the right length (a missing track trips some players).

Output `out/name_001.mp4` and `out/name_001_metadata.txt` (title on line 1,
description after; the format `upload_youtube.py` already reads). The
description holds: both titles, the name, transliteration and rendering, the
explanation line in both languages, the verse or hadith text with its
reference, the tafsir source with its quran.com tafsir link, a
`https://quran.com/S/A` or sunnah.com link, the list source with its grade and the note that scholars
differ on the enumeration, the translation note, both credits, and
`#Quran #NamesOfAllah #AsmaUlHusna`. **The renderer fails if the description
is over 4500 bytes**, because `upload_youtube.py` would otherwise cut it
silently at 4900 bytes and the hashtags and credits are at the end.

## Audio

The tafseer videos have one sound: the verse recitation. A names video needs
the name itself to be heard, because the audience includes people who cannot
read the Arabic. No music anywhere, consistent with the channel.

- **Name clips, recorded once by a person.** `names/audio/NN.mp3`, one per
  name, the name said twice: normal speed, a short pause, then slowly. Quiet
  room, phone is enough, nominative ending as in `name_ar_vocalised`. About 99
  clips of 3 to 4 seconds, a few megabytes committed to the repo. Recording
  checklist for whoever records: say the number first (cut later), keep the
  same distance from the microphone, re-record any clip with background noise.
  Rejected: cutting the word out of the verse recitation (Quran.com per-word
  audio), because the word carries the verse's case ending and often a
  prefixed "and", and it does not exist for the 22 verb-form names or the 5
  hadith names. Rejected: text to speech, because a synthetic voice on the
  names of Allah will be refused by part of the audience and its pronunciation
  of shadda and long vowels is unreliable.
- **Where the sound goes:** title slide, the name clip (slide lasts clip
  length plus 1 s); explanation slide, silence; ayah slide to the end, the
  Alafasy recitation looping with the 1 s pause and the fade, as today. Option
  for the owner: play the clip once more at the start of the ayah slide so the
  name and the verse sit together. For a `hadith` entry: the clip on the title
  slide, then silence to the end.
- **Renderer:** the audio track is built from two inputs, the clip at t=0 and
  the recitation delayed to the ayah slide; both are passed through ffmpeg
  `loudnorm` first so a phone recording and the EveryAyah file sit at the same
  level. The clip's duration comes from `ffprobe`, as the recitation's does.
- **Checker:** `check_names.py` fails a name whose clip is missing, empty, or
  longer than 8 s. Clips are committed before the first render.
- **Credit:** the sources slide and the description name who recorded the
  names ("Names recited by ...") next to the recitation credit.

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
- Pick step reads `state/names_next.txt` and `names/%03d.json`. **When the
  number comes from the pointer (a scheduled run, or a manual run with the
  input left empty) and is above 99, it prints a notice and sets `done=true`
  instead of failing.** A manual run with an explicit bad `name_number` still
  fails, and within 1 to 99 a missing file still fails, as in `render.yml`. Every later step adds the condition to what it already has:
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
  `git pull --rebase origin main`, `git push`. The checkout step gets
  `fetch-depth: 0` so the rebase always has the history it needs (the tafseer
  workflow keeps its shallow checkout; it does not rebase).

After name 99 is uploaded: remove the `schedule` block (keep
`workflow_dispatch` for re-renders) and write the closing change-log entry.

## Order of work

Each step is inert until step 9, so the tafseer pipeline is never at risk and
rollback at any point is deleting the new files (and reverting the two lines
in `upload_youtube.py`).

1. Draft `names/list.json` in two passes. First the mapping: 99 entries with
   `ayahs`, `ayah_note`, transliteration and rendering, and the `hadith`
   entries with verbatim text from sunnah.com. Then the writing: fetch the
   tafsir of each verse (a `fetch` subcommand of `make_names.py` that writes
   `drafts/names_NN.json`, mirroring `make_episodes.py fetch`), and write the
   99 explanation lines with their quotes. Then have the whole file reviewed
   by a qualified person. **Done 2026-12-09 (draft, unreviewed):** the draft
   was produced with scratch scripts before `make_names.py` exists; its
   `build` step will re-verify the same quotes.
2. `scripts/check_names.py` and `tests/fails_names.json`; confirm the fixture
   fails and a hand-made good file passes.
3. `scripts/make_names.py`; build `names/001.json` to `names/099.json`; run
   `python scripts/check_names.py --verify-text names/*.json`. A quote that
   fails verbatim is fixed in `list.json`, never in the generated file.
4. `scripts/render_names.py`; render names 1, 5 and one `hadith` entry
   locally; look at every frame PNG and play the MP4s. Check the longest
   verse in the list fits the ayah slide, and that the description byte check
   passes for the longest hadith entry. Then measure every slide of all 99
   with the real fonts the way the `episode-batch` skill does for tafseer
   batches (Docker, `scripts/batch_tools.py measure` or a names equivalent),
   because the explanation slide has no auto-fit.
5. The two lines in `upload_youtube.py`. Verify with `DRY_RUN=1` that the
   default path and tags are unchanged and that the overrides work. Commit,
   then watch the next scheduled tafseer run succeed and append to
   `state/uploaded.txt` before going on: that run is the real test of the
   default path.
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
   **Then deal with the private test video before the schedule starts.** The
   manual run recorded name 1 in `state/names_uploaded.txt` but did not move
   the pointer, so the first scheduled run will pick name 1, see it listed,
   skip the upload and advance the pointer. Name 1 would stay private for
   good. Either set the test video to public in YouTube Studio, or delete it
   there and remove its line from `state/names_uploaded.txt`. This is the same
   trap the tafseer playlist hit with episode 1 (see the change log).
10. Flip to `public`. The three daily crons run; 99 names take 33 days.
11. README section and change-log entry (and a second entry when the schedule
    is removed after name 99).

## Not in scope

- Custom thumbnails. YouTube picks a frame; the title slide with the large
  name is a good candidate. Setting one by API (`thumbnails.set`, 50 units,
  needs a verified channel) can be added later without touching anything here.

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

Third review (line by line against the code and the tafseer history):

14. The private test upload in step 9 would have left name 1 private forever,
    because the next scheduled run skips an already-listed number and moves
    on. The tafseer playlist hit exactly this with episode 1. Step 9 now says
    what to do with the test video.
15. The audio delay was described as the same as `render.py`, but there the
    ayah is the second slide and here it is the third. The recitation would
    have started during the "where it occurs" slide. Now the delay is the sum
    of the preceding slides.
16. Long hadith text had no size limit and the hadith slide is laid out at a
    fixed size, the same overflow trap the change log records for summary
    lines. Now an excerpt rule and word limits enforced by the checker.
17. `slide_ayah` reads the surah fields, which the checker did not require.
    Added.
18. `make_episodes.py` skips an ayah that already has an episode; copying
    that logic would have dropped the many names that share 59:23 and 59:24.
    Spelled out that repeats are allowed.
19. The README "Rules for every episode" would be read as applying to names
    videos, where rules 2 to 4 cannot hold in phase one. The README section
    now scopes the rules.
20. The `done` output applied only to scheduled runs, so a manual run with an
    empty input after name 99 would fail. Now any pointer-driven run.
21. The upload script change had no live test before the names workflow
    existed. Step 5 now waits for a real tafseer run.
22. Transliteration scheme, `anullsrc` length, rebuild churn of the
    `retrieved` date, and thumbnails were unspecified. Added.

Fourth review (the reworked generator and renderer):

23. The generator was described as importing `fetch_ayah`, which exits unless
    two tafsirs have enough text. That is the tafseer rule and would have
    failed names whose verse has one usable tafsir. Now an own fetch that
    returns whatever exists, and the `fetch` subcommand named in step 1 is
    specified.
24. Explanation lines had no length limit while the slide is fixed-size.
    Word limits added to the checker.
25. A `hadith` entry has no recitation but would have carried the recitation
    credit. Omitted for those entries.
26. The Bukhari and Muslim references for the un-enumerated hadith were
    named without numbers. Added, with a check for the reviewer.
27. `git pull --rebase` on a depth-1 checkout can lack history. The names
    workflow checks out with full depth.

Fifth review (after the data draft, and the sound question):

28. The videos had no sound for the name itself, only the verse recitation,
    so a non-Arabic speaker would never hear the name on its own and the five
    hadith-only names would be silent. Added the "Audio" section: a human
    recording of each name, committed to the repo, with a gate check.
29. The data draft stores the bare name but the title slide was specified
    with tashkeel. Added `name_ar_vocalised`, copied from the Tirmidhi text.
30. The hadith-only entries turned out to be Al-Wajid, Ar-Rashid, As-Sabur,
    Al-Muqaddim and Al-Mani', not the list guessed earlier; the data section
    now matches the draft, and Al-Mu'akhkhir is a verb-form entry on 14:42.
31. The explanation slide fit was only a word limit. The 99 lines were run
    through the row arithmetic in `scripts/batch_tools.py`; the tallest reach
    about 674 px of 880, so there is headroom for the occurrence line. The
    Docker measurement stays as the proof.
32. The review document had no overview. It now opens with an index table of
    all 99 (verse, classification, source, flag) before the entries.

## Traps to write into the change log when done

- `render_names.py` depends on helper names in `render.py`; renaming one
  breaks the names renderer, and the local render in step 4 is the check.
- A manual upload of a name that the schedule has not reached yet gets
  skipped by the schedule later and keeps whatever privacy it was uploaded
  with. Manual uploads are for tests only, and the test video is made public
  or deleted (with its line removed) before the schedule reaches it.
- The `done` output in the pick step is what stops red runs after name 99;
  removing it brings them back.
- Explanation lines must pass the same verbatim check as tafseer lines; a
  line without an excerpt is a rule 1 violation even if it is true. Fix the
  line or the quote in `names/list.json`, never by editing `names/NNN.json`.
- A missing name clip must fail the gate, not fall back to silence; a video
  without the name spoken is the one thing this playlist exists to avoid.

## Open decisions for the owner

- The new playlist name (needed at step 6).
- Who records the 99 name clips, and whether the clip plays once or twice on
  the title slide (needed before step 4).
- The reviewer's answers to the points at the top of
  `docs/plans/99-names-review.md`.
