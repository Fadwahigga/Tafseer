# Plan: 99 Names of Allah playlist

Written 2026-12-09, reviewed ten times the same day against the current scripts,
the workflow and the official YouTube quota documentation. Live since the night of
2026-12-09; brought in line with the running setup on 2026-12-11 (the workflow, quota,
shared resources and status sections). The order of work, the verification checklist and
the review findings are kept as the record of how it was built. For how every playlist runs
now, `docs/BEHAVIOR.md` is the reference.

## Goal

A second playlist, one video per name: the name in Arabic, its transliteration
and English rendering, one explanation line quoted from a named tafsir, an
ayah where it occurs with its recitation and translation, and the sources.
The name is heard twice on the title slide and once more as recited in the
verse. 99 videos, **3 uploads a day, finished in 33 days**, same look as the
tafseer videos. The tafseer pipeline keeps running
exactly as it does today.

## YouTube API quota (checked 2026-12-09)

The official quota page now gives every project three separate daily buckets:
100 `search.list` calls, **100 `videos.insert` calls**, and 10,000 units for
all other endpoints. An upload costs 1 call from its own bucket, and
`playlistItems.insert` costs 50 units from the 10,000 pool. Token refresh is
not a YouTube API call.

Each upload also spends units from the 10,000 pool: `playlistItems.insert` 50,
`thumbnails.set` 50, the uploader's same-title check about 3 (`channels.list`
and one or two `playlistItems.list`, 1 each), and on tafseer only two
`captions.insert` at 400 each (Arabic and English). Costs re-checked against
the official quota page on 2026-12-11.

| Per day | videos.insert calls (of 100) | units (of 10,000) |
|---|---|---|
| Tafseer, 5 uploads (with captions) | 5 | 5 x 903 = 4,515 |
| Names, 2 uploads | 2 | 2 x 103 = 206 |
| Duas, 1 upload | 1 | 103 |
| Juz Amma, 1 upload | 1 | 103 |
| Total | 9 | about 4,930 |

(The plan started at 3 names a day; on 2026-12-12 the schedule became 9 a day,
tafseer 5 and names 2, after the channel refused uploads at 10 in 24 hours, see
below. The table counts today's schedule. Captions dominate: each extra tafseer
upload costs about 900 units.)

So 3 names a day fit from day one with no quota request, and a manual re-run
costs 1 call and about 100 units (900 for a tafseer episode). (An earlier draft
of this plan used the old 1600 units per upload and called this a blocker. That
number is no longer what the documentation says.)

**Checked before step 9 (done 2026-12-09):** Google Cloud, APIs and Services,
YouTube Data API v3, Quotas showed the separate "videos.insert per day" quota.
Had it shown only the single 10,000 unit quota with uploads at 1600, a quota
extension would have been needed through the YouTube API Services form.

Separate from the API: YouTube caps uploads per channel per day (the API
error is `uploadLimitExceeded`). The channel must be phone-verified. Measured
from 2026-12-09 to 12: the limit moves. YouTube refused uploads with 10, 11 or
12 in the 24 hours before and accepted every one with 9 or fewer, so
`scheduler.yml` schedules 9 a day, starts a run only with 9 or fewer in the last
24 hours, and pauses every playlist for 3 hours after a refusal. Using a second Google Cloud project to get more quota is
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
| Word-clip helper | none | `scripts/names_audio.py` (shared by `make_names.py` build and `render_names.py`) |
| Committed audio | none (recitation fetched at render) | `names/audio/*.m4a` and `names/audio/manifest.json` (name clips); word clips and recitation fetched at render |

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

- **Both workflows commit to `main`.** `names.yml` has its own concurrency
  group (`tafseer-names`, `cancel-in-progress: false`, `queue: max`). The plan
  first shared `tafseer-daily` with `render.yml`, but a shared group keeps only
  one pending run and cancels the rest, so queued runs were dropped. The two can
  now run at the same time; that is safe because their state files do not
  overlap and the save step runs `git pull --rebase origin main` before
  `git push`, up to three tries. The names slots still sit 90 minutes from the
  tafseer slots.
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
- **Sound:** no music. The name clips come from the Wikimedia Commons set by
  Mohammed Sadiq, after the owner has listened to a few, and the author is
  asked first to also release the set as CC BY (message below). If he agrees,
  the videos keep YouTube's standard licence; if there is no answer within two
  weeks, the owner chooses between publishing the videos CC BY-SA 4.0 and
  recording the names. "Allah" (name 1) comes from the Quran.com word clip of
  اللَّهُ in 59:22, since the set has no clip for it.
- **Playback:** on the title slide the name clip plays twice (normal, then
  slow, so the Commons 3 s clip is played once and then once more stretched by
  about 1.4 with `atempo`, or the clip is simply repeated if stretching sounds
  wrong). At the start of the ayah slide the Quran.com word clip plays once for
  the 72 verbatim names, labelled "the name as recited in the verse", then
  the full recitation starts. Hadith names: title clip only.
- **Playlist name:** أسماء الله الحسنى | 99 Names of Allah.
- **Review of the 99 entries:** the owner states the entries are reviewed;
  a second one-by-one pass was done in this session (see the review document
  and the status below). README rule 6 (a qualified person reviews before
  publication) remains the owner's responsibility to confirm.

### Message to the author of the Commons clips (to post on his talk page)

Post at `https://commons.wikimedia.org/wiki/User_talk:Sadiqmmm`:

> Assalamu alaikum. Thank you for the 99 pronunciation clips of the names of
> Allah you uploaded in 2014 (01-ar-rahman.ogg to 99-as-sabur.ogg). We run a
> small non-commercial YouTube channel that publishes one video per name with
> the name, a verse and a line of tafsir, and we would like to use your clips
> so viewers can hear each name. They are CC BY-SA 4.0, and because a video
> is an adaptation under that licence we would have to publish every video as
> CC BY-SA too. Would you be willing to also release the set under CC BY 4.0
> (or CC0), for example by adding the second licence template to the file
> pages? We will credit you by name and link to the file pages in every video
> description either way. Jazakum Allahu khairan.

## Status

- 2026-12-09: step 1 drafted. `names/list.json` holds all 99 entries with
  their verse mapping, English rendering and explanation line, and every quote
  verified verbatim against the API text (89 from al-Sa'di, 11 from
  al-Muyassar, none needed Ibn Kathir). `docs/plans/99-names-review.md` is
  the human-readable version for the qualified reviewer, with the points to
  decide listed at the top. Committed with the episode batch of the same
  evening. The owner states the entries are reviewed; a second one-by-one
  reading of all 99 was done in this session (two small fixes, below).
  Confirming README rule 6 (a qualified person) stays with the owner.
- 2026-12-09, later: `scripts/names_audio.py` written and verified (first code of
  the plan, step 3/4 material pulled forward because it is self-contained):
  word lookup in the verse, position-based clip URL, render-time download with
  a hard failure. All 72 verbatim names locate, 75 clip URLs exist, compound
  names join, a 404 fails. Change-log entry written. Not committed.
- 2026-12-09, late evening: steps 2 to 7 done in one session. `check_names.py`
  with its failing fixture, `make_names.py` (`fetch`, `build`, `fetch-audio`),
  `render_names.py`, `names_tools.py`, `names.yml`, the 99 built files, the 98
  Commons clips with their manifest, the state files, the two lines in
  `upload_youtube.py`, the README section. Verified: 99 files pass the gate and
  the API text check; Docker measure clean (tightest explanation slide 654 of
  850 px); five full Docker renders (1, 5, 65, 84, 85) with the audio timeline
  checked by silence detection. Change-log entry written. Nothing committed;
  the owner pushes. Deviations from the plan text: the clip set has three
  uploaders, so the credit is per file; the ayah caption is one Arabic line;
  the Tirmidhi grade is "Da'if (al-Albani)" (verified on the hadith CDN) with
  the Darussalam wording left for the reviewer to add if confirmed.
  **Remaining for the owner:** listen to a few clips in `names/audio/`; post the
  licence message; email audio@quran.com; create the playlist and put its id
  in `names.yml`; check the Quotas page; one manual private run, then make the
  test video public or delete it and clear its line; flip the two settings;
  remove the schedule block after name 99.
- 2026-12-09, night: switched on. Independent review of the whole commit found
  one gap, fixed: the save step advanced `state/names_next.txt` on scheduled
  runs even with uploads off (now requires `UPLOAD_TO_YOUTUBE` true). Manual
  render-only run of name 1 on GitHub Actions passed. Owner decisions: Quotas
  page shows the separate upload bucket (all three crons on); no private test,
  straight to public; licence line `CC BY-SA 4.0` stated in every description.
  Playlist `PLXsWnv9xvb4s` created, order "Date added (oldest)". Steps 6 to 10
  done; step 9's private run skipped by decision. **Still open:** licence
  message to the Commons author, reciter name for `WORD_RECITER`, rule 6
  review confirmation, and the closing entry after name 99.
- 2026-12-10: custom thumbnails added (the channel is phone-verified);
  `render_names.py` writes `name_NNN_thumb.jpg` and the uploader sets it. The
  `schedule:` block was removed from `names.yml` because GitHub's timer fired
  only 2 of 9 slots that day; `scheduler.yml` now starts it.
- 2026-12-11: `scheduler.yml` is started hourly by cron-job.org. A run with no
  number steps past names already in `state/names_uploaded.txt`, and a typed
  number above 99 fails. **Still open:** the same as on 2026-12-09, less the
  schedule removal, which no longer applies.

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
   "review_flag": null, "name_ar_vocalised": "الرَّحْمَنُ"}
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
  "id": 2, "name_ar": "الرحمن", "translit": "Ar-Rahman",
  "rendering_en": "The Most Merciful",
  "ayahs": "59:22", "ayah_note": "name", "hadith_ref": null,
  "surah": 59, "surah_name_ar": "الحشر", "surah_name_en": "Al-Hashr",
  "ayah_text_ar": "...",
  "ayah_text_source": "Quran Foundation API v4, quran/verses/uthmani, verse_key 59:22, retrieved 2026-12-09.",
  "translation_en": "...", "translation_edition": "Saheeh International",
  "translation_translator": "Saheeh International",
  "list_source": {"name": "Jami' at-Tirmidhi 3507", "grade": "Da'if (Darussalam)", "url": "https://sunnah.com/tirmidhi:3507"},
  "explanation": {"ar": "...", "en": "...", "source_ids": ["saadi"]},
  "sources": [{"id": "saadi", "name_ar": "تفسير السعدي", "name_en": "Tafsir al-Sa'di (Arabic)",
               "author": "Abd al-Rahman al-Sa'di", "url": "https://quran.com/59:22/tafsirs/ar-tafseer-al-saddi",
               "passage_ref": "...", "retrieved": "2026-12-09", "excerpt": "verified verbatim span"}],
  "translation_note": "...",
  "name_ar_vocalised": "الرَّحْمَنُ",
  "name_audio": {"file": "names/audio/02.m4a", "author": "Mohammed Sadiq", "licence": "CC BY-SA 4.0",
                 "url": "https://commons.wikimedia.org/wiki/File:01-ar-rahman.ogg"},
  "word_audio": [{"word": "ٱلرَّحْمَـٰنُ", "url": "https://audio.qurancdn.com/wbw/059_022_012.mp3"}],
  "title_ar": "الرحمن | أسماء الله الحسنى (2)",
  "title_en": "Ar-Rahman, The Most Merciful | 99 Names of Allah (2)"
}
```

(`id` 1 is Allah; the example shows name 2.) `name_audio` is copied from
`names/audio/manifest.json`; `word_audio` is computed at build time and is
empty for `verb` and `hadith` entries.

For a `hadith` entry the verse fields are null, `hadith_ref` is filled, and
`sources` point at the tafsir of `source_ayah`. `translation_note` is the
tafseer note plus the sentence that the English rendering of the name is the
channel's translation.

## Scripts

### `scripts/make_names.py`

Three subcommands (`fetch`, `build`, `fetch-audio`), the first two mirroring
`make_episodes.py`. Imports `get`, `strip_html`,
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
that name with the quote text in the message, as `build_episode` does. For a
`name` entry it also locates the name's word(s) in the verse (normalising
dagger alif, hamza seats and pause marks), writes `word_audio` with the
position-based CDN path and verifies each with a HEAD request. It copies the
entry's `name_audio` from `names/audio/manifest.json` and fails if it is
missing. Idempotent: when the fetched text equals the existing file's text,
the existing `retrieved` date is kept so a rebuild does not churn 99 files in
git. About 400 API calls for the full list; fine with the existing User-Agent.

`python scripts/make_names.py fetch-audio` is the one-time download of the
Commons name clips described under "Audio"; it is run by hand, never by the
workflow.

### `scripts/names_audio.py` (written 2026-12-09)

The word-clip logic lives in one module so `make_names.py build` and
`render_names.py` cannot drift: `verse_words(key)` (real words from the API,
ayah-number token dropped), `word_positions(words, name_ar)` (1-based
positions, consecutive words for the compound names, `None` when the name is
not in the verse verbatim), `clip_urls(key, positions)`, `url_exists(url)`
(HEAD, for build-time verification) and `fetch_word_clips(urls, dest_dir)`
(render-time download, re-encoded join for several clips, `SystemExit` on any
missing or empty clip or zero duration). `build` stores the URLs in
`word_audio`; `render_names.py` calls `fetch_word_clips` with them. The
matcher is deliberately strict (verse spelling and grammar only) and is
applied to `name` entries only; `python scripts/names_audio.py 55:27 "ذو
الجلال والإكرام" out/` is the manual check.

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
- any `grade` (in `hadith_ref` or `list_source`) does not match
  `^(Sahih|Hasan|Da'if)( \([^)]+\))?$`. The draft's Tirmidhi grade currently
  reads "Da'if (al-Albani; Darussalam grade to confirm on sunnah.com)", which
  is a note to the reviewer, not a grade; it must be replaced by the final
  wording before build, otherwise the note would be rendered onto the sources
  slide;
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

1. Title, two plays of the name clip plus 1 s (about 9 s): the number,
   `name_ar_vocalised` in gold at about 160 px, transliteration, English
   rendering, and "أسماء الله الحسنى / 99 Names of Allah", while the name
   clip plays normal then slow.
2. Explanation, `duration_for(ar, en)`: the sourced line in Arabic and
   English with "Source: <name>" under it, laid out like `slide_line` in
   `render.py`, plus one short line saying the name appears in the verse,
   appears as a verb or related form in the verse, or is reported in a hadith.
3. Ayah, word clip plus 0.5 s plus recitation plus 1.5 s (recitation plus
   1.5 s when there is no word clip): `slide_ayah(ep)` unchanged for the verse
   block, with the caption "the name as recited in the verse: <word>" added at
   the bottom for verbatim names (a `render_names.py` function draws the
   caption over the frame `slide_ayah` returns, so `render.py` stays
   untouched). For a `hadith` entry this slide instead shows `text_ar`,
   `text_en`, collection, number and grade, for `duration_for(text_ar,
   text_en)`.
4. Sources, 7 s: the tafsir source(s) with author, the list source with its
   grade, the quran.com or sunnah.com link, the Quran Foundation credit in
   both languages, the recitation credit (omitted, on the slide and in the
   description, for a `hadith` entry that has no recitation), and "The
   English rendering of the name is the channel's translation".

Audio: see the "Audio" section. The recitation's `adelay` is the sum of the
durations of the slides before the ayah slide (title plus explanation) plus
the word clip and its 0.5 s gap, not `TITLE_SEC`, because in this layout the
ayah is the third slide, not the second.

Output `out/name_001.mp4`, `out/name_001_thumb.jpg` (added 2026-12-10, the
names counterpart of the episode thumbnail) and `out/name_001_metadata.txt` (title on line 1,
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

### What plays, and when (decided 2026-12-09)

1. **Title slide:** the name clip, normal speed, then a 0.5 s pause, then the
   same clip slowed by a factor of about 1.4 with ffmpeg `atempo=0.7` (if the
   slowed version sounds wrong to the owner, the clip is simply repeated).
   Slide length: both plays plus 1 s. For "Allah" (name 1), which the Commons
   set lacks, the clip is the Quran.com word clip of اللَّهُ in 59:22
   (`wbw/059_022_002.mp3`), a different voice; acceptable for one video.
2. **Explanation slide:** silence.
3. **Ayah slide:** for the 72 verbatim names, the Quran.com word clip of the
   name as it stands in the verse plays once, then after 0.5 s the Alafasy
   recitation of the whole verse starts and loops with the 1 s pause and the
   fade to the end, as today. A caption at the bottom of the slide reads
   "the name as recited in the verse: <word>" in both languages for the whole
   slide. For the 22 verb-form names there is no word clip (the related
   verb clips exist and were verified, but playing a verb and calling it the
   name would mislead; not used). For the 5 hadith names there is no
   recitation: after the title slide the track is silence to the end.
4. **Sources slide:** silence (the recitation loop, where present, continues
   from the ayah slide through it, as in the tafseer videos).

### Name clips: source (decided 2026-12-09, pending the author's answer)

- **Chosen:** Set A on Wikimedia Commons, category "Arabic pronunciation of
  names of God in Islam": 99 files `01-ar-rahman.ogg` to `99-as-sabur.ogg`
  (three are named `37 al-kabir.ogg`, `42 al-karim.ogg`, `49 al-baith.ogg`),
  uploaded 2014 by Mohammed Sadiq (User:Sadiqmmm, "produced by
  GraphicJunction.com", own work), licence CC BY-SA 4.0, 3.0 s each, 44.1 kHz
  stereo, quiet (mean about -24 dB). It follows the popular list (Al-Ahad at
  67, no "Allah"), so it covers 98 of our 99. Mapping to our list: our
  Al-Maajid, Al-Qawiyy, Al-Waliyy, Al-'Afuww and Al-Jami' are their
  `65-al-majid`, `53-al-qawi`, `55-al-wali`, `82-al-afuw`, `87-al-jame`. The
  numbering rule, checked against both lists: our 2 to 67 are their 1 to 66,
  our 68 to 99 are their 68 to 99, and their 67 (al-ahad) is not used.
  `fetch-audio` matches by name, not by this rule, and writes the rule's
  result into the manifest for a human to check.
- **Licence path:** the author is asked first to also release the set as
  CC BY 4.0 or CC0 (message in "Decisions taken"). If he agrees, the videos
  keep YouTube's standard licence and carry a credit line. If there is no
  answer within two weeks of posting, the owner chooses between (a) using the
  set anyway and publishing every names video as CC BY-SA 4.0, stated in the
  description with the credit and file page link (YouTube's own licence menu
  offers only CC BY, so the statement goes in the text; monetisation is
  allowed; others may reuse the videos under the same terms), and (b)
  recording the 99 names: a person, quiet room, phone is enough, each name
  once at normal speed with the nominative ending as in `name_ar_vocalised`
  (the renderer makes the slow repeat), one voice for all 99.
- **Before use:** the owner listens to a handful of clips (clear human voice,
  correct pronunciation); the reviewer confirms the pronunciation of a sample.
  Neither could be checked from this session.
- **Fetching:** `python scripts/make_names.py fetch-audio` downloads the 98
  files once from Commons with a 2 s pause between requests (Commons answered
  HTTP 429 to a burst of five requests during the check), converts each to
  `names/audio/NN.m4a` (mono AAC, `loudnorm` to -16 LUFS, leading and trailing
  silence trimmed), and writes `names/audio/manifest.json`: per name the
  source file title, file page URL, author, licence and the download date, plus
  the entry for name 1 pointing at the Quran.com word clip. The clips and the
  manifest are committed; nothing about the Commons clips is fetched at
  render time. Each manifest entry has a `kind`: `file` (a committed clip,
  the 98 Commons names) or `url` (name 1, the Quran.com word clip, fetched at
  render time under the Quran Foundation terms). The checker and the renderer
  handle both kinds.

### Word clips from the Quran Foundation API (checked 2026-12-09)

- Quran.com serves a free per-word recitation clip for every word at
  `https://audio.qurancdn.com/wbw/SSS_AAA_PPP.mp3`. All 72 verbatim names
  resolve to an existing clip (74 files checked, none missing; the two compound
  names take 2 and 3 consecutive clips, concatenated at render time).
- Terms: the developer terms allow this audio in social-media videos as
  end-user use, with credit to Quran Foundation and the reciter, downloaded
  at render time and not rehosted, which is how `fetch_recitation` already
  treats EveryAyah. The word clips are therefore fetched at render time, like
  the recitation, not committed, and a failed download fails the render, the
  same policy `fetch_recitation` applies (no silent video goes out).
- The word keeps the verse's grammatical form (الرَّحْمَنُ in 59:22, but
  اللَّهِ in 1:1, الْكَرِيمِ in 82:6, and indefinite forms such as غَفُورٌ,
  رَقِيبًا, حَسِيبًا, مُقِيتًا in about 15 names). That is why the caption
  says "as recited in the verse" and shows the word.
- **Trap:** the API's `audio_url` field counts pause marks (ۖ ۗ ۚ) as words,
  so for any word after a pause mark it points to a file that does not exist
  (24 of 71 paths were 404 in the check). `make_names.py build` computes the
  path from the word's 1-based position among real words, stores it in
  `names/NNN.json` as `word_audio`, and verifies it with a HEAD request.
- The reciter of the word-by-word audio is not named in the API or docs. Ask
  audio@quran.com before the first upload; the credit line reads "Word
  recitation: <reciter> (Quran.com)" and falls back to "Quran.com word-by-word
  recitation" if no answer arrives.

### Checked and not used

- Set B on Commons: 40 files `Ar-<name>.oga`, 2011, anonymous Mechanical
  Turk donors, CC0, about 1 s each, 16 kHz mono. Lower fidelity and only 40
  names; kept as a fallback for single names if a Set A clip is unusable.
- Hisn al-Muslim (hisnmuslim.com, free API): a human recording of the
  after-prayer dhikr containing "لا مانع لما أعطيت" (item 67, 23 s); reuse
  terms not published. Not needed once Set A covers Al-Mani'.
- YouTube "copyright free" videos: re-uploads of other people's nasheeds, one
  admitting it re-edited another creator's video; CC labels not trustworthy.
  One Arabic channel (واحة القلوب) publishes its own 30 s episode per name
  under CC BY; not needed. Ordinary videos are not an option at all (the
  recording belongs to the uploader and YouTube's terms forbid downloading).
- Internet Archive: a 90 minute lecture series and a continuous 3.5 minute
  sung track (same recording as the CC0 Commons file) with no gaps between
  names; neither yields clips. The per-name item found there is 98 lectures of
  10 minutes each by Dr al-Ridwani, useful reading for the reviewer, no
  licence.
- IslamicAPI's Asma ul Husna endpoint (free, needs a key, per-name MP3s, no
  reciter, licence or reuse terms); GitHub datasets with audio (provenance
  unknown, one is text to speech, one has an unanswered licence question);
  text to speech of any kind (a synthetic voice on the names of Allah will be
  refused by part of the audience, and its handling of shadda and long vowels
  is unreliable).

### Renderer, checker, credit

- **Renderer:** the audio track is assembled from the committed name clip
  (played twice as above), the word clip (downloaded at render time for
  verbatim names) and the recitation (downloaded at render time). The three
  come as 44.1 kHz stereo Ogg, 16 kHz or 44.1 kHz MP3 and 44.1 kHz MP3, so
  each input is first forced to one format (`aformat=sample_rates=44100:
  channel_layouts=stereo`) before any concat or mix, or ffmpeg refuses or
  produces garbage. Levels: `loudnorm` on the recitation and on the name clip
  (both long enough), but a measured gain for clips under about 3 s (the word
  clips are 1 to 2 s): `loudnorm` needs roughly 3 s of audio to measure and
  misbehaves on shorter input, so the renderer measures peak or mean with
  `volumedetect` and applies `volume=` to reach the same target. Delays
  are computed from `ffprobe` durations: the word clip starts at the ayah
  slide; the recitation starts at the ayah slide plus word clip plus 0.5 s.
  Where a part is absent (no word clip, no recitation) the track is padded
  with silence to the video length with `apad`, so the MP4 always has an audio
  track (a missing track trips some players).
- **Checker:** `check_names.py` fails a name whose manifest entry is missing,
  lacks author, licence or source URL, or has an unknown `kind`; for `kind:
  file`, whose clip file is missing, empty or longer than 8 s; for `kind:
  url`, whose URL is not https on `audio.qurancdn.com`; and whose
  `word_audio` (for a `name` entry) is not an https URL on
  `audio.qurancdn.com`.
- **Credit:** the sources slide and the description carry "Name
  pronunciation: Mohammed Sadiq (Wikimedia Commons, CC BY-SA 4.0)" with the
  file page link in the description, "Word recitation: <reciter>
  (Quran.com)", the recitation credit (omitted for hadith entries), and the
  Quran Foundation credit as today. If the videos are published CC BY-SA, the
  description also carries "This video is licensed CC BY-SA 4.0".

## Workflow `.github/workflows/names.yml`

A copy of `render.yml` with these differences:

- `name: Render and upload 99 Names episode`.
- No `schedule:` block. `scheduler.yml` starts it at 07:30 and 13:30 UTC
  (10:30 AM and 4:30 PM Riyadh; three a day until 2026-12-12), 90 minutes from
  the tafseer slots (03, 06, 09, 12, 15 UTC), and stops starting it once no name up to 99 is
  left. Trigger: `workflow_dispatch` with an optional `name_number` input.
- `env`: `YOUTUBE_PRIVACY: "public"`, `UPLOAD_TO_YOUTUBE: "true"`,
  `YOUTUBE_PLAYLIST_ID: "PLXsWnv9xvb4s"`, `UPLOADED_FILE: state/names_uploaded.txt`,
  `YOUTUBE_TAGS: "Quran,Names of Allah,Asma ul Husna"`,
  `NAMES_VIDEO_LICENCE: "CC BY-SA 4.0"`, `WORD_RECITER: ""` (empty until
  audio@quran.com answers).
- `concurrency.group: tafseer-names` with `queue: max` (see above).
- Pick step reads `state/names_next.txt` and `names/%03d.json`, then steps past
  any name already in the uploaded list. **When the number comes from the
  pointer (a manual run with the input left empty, or a run the scheduler
  started) and is above 99, it prints a notice and sets `done=true` instead of
  failing.** A typed `name_number` that is not 1 to 99 fails, and within 1 to
  99 a missing file still fails, as in `render.yml`. Every later step adds the condition to what it already has:
  `if: steps.pick.outputs.done != 'true'` on check, render and artifact;
  `if: env.UPLOAD_TO_YOUTUBE == 'true' && steps.pick.outputs.done != 'true'`
  on upload; `if: success() && steps.pick.outputs.done != 'true'` on save
  state.
- Gate: `python scripts/check_names.py <file>`.
- Render: `python scripts/render_names.py <file> out`.
- Artifact `name-N`: the video, its metadata and its thumbnail.
- Upload: the same script with `out/name_NNN.mp4`,
  `out/name_NNN_metadata.txt`, `N`; it also sets `out/name_NNN_thumb.jpg`.
- Save state: moves `state/names_next.txt` only for a run started without a
  number that really uploaded (with uploads off, a run would otherwise use up
  a name that was never uploaded), then `git add state/`, commit
  `Update names state after name N`, and up to three tries of
  `git pull --rebase origin main` and `git push`. The scheduler counts that
  commit message, so it must not change. The checkout has `fetch-depth: 0` so
  the rebase has the history it needs.

After name 99 is uploaded nothing needs removing: the scheduler stops by
itself. Write the closing change-log entry.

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
   In parallel, three things that take calendar time: (a) the owner listens
   to a handful of the Commons clips and posts the licence message to the
   author's talk page (text in "Decisions taken"); (b) email audio@quran.com
   for the name of the word-by-word reciter; (c) once the clips are approved
   by ear, run `make_names.py fetch-audio` and commit `names/audio/`. The
   two-week wait for the author's answer runs alongside steps 2 to 8 and must
   be settled before step 9, because it decides the licence text in every
   description.
2. `scripts/check_names.py` and `tests/fails_names.json`; confirm the fixture
   fails and a hand-made good file passes.
3. `scripts/make_names.py`; build `names/001.json` to `names/099.json`; run
   `python scripts/check_names.py --verify-text names/*.json`. A quote that
   fails verbatim is fixed in `list.json`, never in the generated file.
4. `scripts/render_names.py`; render names 1 (the word-clip voice), 5, one
   `hadith` entry and one compound name (84 or 85, three concatenated word
   clips) locally; look at every frame PNG and play the MP4s. Check the longest
   verse in the list fits the ayah slide, and that the description byte check
   passes for the longest hadith entry. Then measure every slide of all 99
   with the real fonts the way the `episode-batch` skill does for tafseer
   batches (Docker, `scripts/batch_tools.py measure` or a names equivalent),
   because the explanation slide has no auto-fit.
5. The two lines in `upload_youtube.py`. Verify with `DRY_RUN=1` that the
   default path and tags are unchanged and that the overrides work. Commit,
   then watch the next scheduled tafseer run succeed and append to
   `state/uploaded.txt` before going on: that run is the real test of the
   default path. (Repo convention from the `episode-batch` skill: the session
   commits, the owner pushes with `! git push origin main`. Every step here
   that says "commit" means that.)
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

- Custom thumbnails, at first. They were added on 2026-12-10 once the channel
  was phone-verified (see "Status").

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
- The owner has listened to the name clips of at least five videos, including
  Allah (the one word-clip voice) and one hadith entry, and the licence line
  in the description matches the author's answer (CC BY credit, or the
  CC BY-SA statement).
- The word-by-word reciter credit is either confirmed by audio@quran.com or
  uses the fallback wording.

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

Sixth review (plan and data together, after the audio research):

33. Ten explanation lines used words that come from the verse al-Sa'di cites
    rather than from the quoted passage (for example "ويبقى" with "ذو الجلال"
    for Al-Baqi, "وكفى بربك هاديا" for Al-Hadi, "ورفع بعضكم فوق بعض درجات"
    for Al-Muqaddim, "وحده" for Al-Mani', Ad-Darr and An-Nafi'). The quotes
    were widened to include the bracketed verse words as al-Sa'di quotes them,
    and Al-Baqi's line was rewritten; all 99 re-verified verbatim.
34. Transliteration was inconsistent on final shadda: Al-'Ali beside
    Al-Waliyy and Al-Qawiyy. Now Al-'Aliyy, and the scheme is written into
    the review document.
35. "The Self-Sufficient Finder" for Al-Wajid read awkwardly. Now "The
    Finder".
36. The decisions section still said the name audio would be a human
    recording, while the audio section had grown three options. Decisions and
    open items now match the audio section, and the checker and credit rules
    cover a downloaded set with a manifest.
37. The review document now states the transliteration scheme and the
    Al-Khafid classification note, so the reviewer is not left to infer them.

Seventh review (one-by-one reading of the 99 entries, after the decisions):

38. Al-'Aliyy's English line still began "Al-'Ali:" after the transliteration
    fix. Corrected.
39. Al-Mu'min's rendering ("The Granter of Security") did not match its
    sourced line, which follows al-Sa'di's meaning (the One who affirms His
    messengers with proofs). Rendering now carries both classical senses:
    "The Affirmer, Granter of Security".
40. Everything else held: each line is covered by its quote, each English
    line matches its Arabic line, the five flags are still the right five,
    and the verse classifications stand (Al-Khafid noted as a related form).

Eighth review (the whole plan after the four decisions):

41. The audio section still described the pre-decision design (a human
    recording as the only source, the clip once, two audio inputs) while the
    decisions section said Commons clips, twice, plus the word clip. The
    section was rewritten around the decisions, with the research kept as
    "checked and not used", and the slide timings, renderer, checker and
    credit paragraphs were updated to three audio sources.
42. The data schema had no place for the audio: `name_audio` (from the
    committed manifest) and `word_audio` (computed at build) are now in the
    generated file, with checker rules; the manifest is specified, and the
    mapping between our numbering (Allah first) and the Commons numbering
    (Al-Ahad at 67) is a manifest matter, called out as a trap.
43. `make_names.py` had no download step for the clips and no word-audio
    logic at build. `fetch-audio` and the position-based word lookup are now
    specified, with the HEAD check.
44. The order of work did not carry the two calendar waits (the author's
    answer, the reciter's name) and did not say by when they must be settled.
    Now both run alongside steps 2 to 8 and gate step 9.
45. The verification checklist had no listening step and no licence-line
    check. Added.
46. "Allah" has no Commons clip; the plan now says which clip is used for it
    and that it is a different voice.
47. The generated-file example used Al-Rahman with id 1 and verse 1:3, which
    matched neither the Tirmidhi order (Allah is 1) nor the draft (Al-Rahman
    is on 59:22). Corrected.

Ninth review (the rewritten audio section against the data):

48. The numbering relation between our list and the Commons set was stated
    wrongly ("their 1 to 98 with 67 skipped"). Checked name by name: our 2 to
    67 are their 1 to 66, our 68 to 99 are their 68 to 99. Corrected, and the
    download step matches by name rather than trusting the rule.
49. The committed audio folder was missing from the isolation table, so a
    reader checking "only the files listed in this plan" would have flagged
    it. Added.
50. The render-time download of word clips had no failure policy. Now it
    fails the render, like the recitation.
51. The local render test did not cover a compound name, the only case where
    word clips are concatenated. Added.

Tenth review (mixing details, on-screen leakage, repo conventions):

52. The Tirmidhi grade in the draft is a reviewer note ("to confirm on
    sunnah.com") that would have been rendered onto the sources slide. The
    checker now accepts only a real grade pattern, so build fails until the
    reviewer finalises it.
53. Three recordings in three formats would have been fed to ffmpeg without a
    common format, and `loudnorm` would have been applied to 1 s word clips
    that it cannot measure. Both now specified.
54. Name 1's clip is a URL, not a committed file, but the manifest and the
    checker only knew files. Manifest entries now have a `kind`.
55. The plan said "commit" without the repo's convention that the owner
    pushes. Stated once in the order of work.

## Traps to write into the change log when done

- `render_names.py` depends on helper names in `render.py`; renaming one
  breaks the names renderer, and the local render in step 4 is the check.
- A manual upload of a name that the schedule has not reached yet gets
  stepped past by the scheduled runs later and keeps whatever privacy it was
  uploaded with. Manual uploads are for tests only, and the test video is made public
  or deleted (with its line removed) before the schedule reaches it.
- The `done` output in the pick step is what stops red runs after name 99;
  removing it brings them back.
- Explanation lines must pass the same verbatim check as tafseer lines; a
  line without an excerpt is a rule 1 violation even if it is true. Fix the
  line or the quote in `names/list.json`, never by editing `names/NNN.json`.
- A missing name clip must fail the gate, not fall back to silence; a video
  without the name spoken is the one thing this playlist exists to avoid.
- Quran.com word clip paths come from the word's position, never from the
  API's `audio_url`, which miscounts after pause marks.
- Commons rate-limits bursts (HTTP 429); the name clips are fetched once with
  a pause and committed, never at render time.
- The Commons set is numbered for the popular list (Al-Ahad at 67, no Allah);
  the manifest, not arithmetic, maps our numbers to its files.

## Open decisions for the owner

- The new playlist name (needed at step 6).
- Who records the 99 name clips, and whether the clip plays once or twice on
  the title slide (needed before step 4). And whether to add the Quran.com
  word clip on the ayah slide for the 72 verbatim names (recommended).
- The reviewer's answers to the points at the top of
  `docs/plans/99-names-review.md`.
