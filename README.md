# Tafseer: daily Quran verses with sourced tafsir

A daily landscape video (1920x1080, a regular video, not a Short): the ayah text with its recitation (Mishary Rashid Alafasy, downloaded per ayah from EveryAyah.com, starting on the ayah slide and repeating until the video ends), a short Arabic and English summary of tafsir, the named sources, and the Quran Foundation credit. A verse too long to share a frame with its translation (2:282 is the first) gets two ayah slides: the verse, then the translation.

## Rules for every episode
1. Explanations come only from named tafsir. Nothing in a summary line is the channel's own opinion.
2. At least 2 different tafsirs per episode. Default pair: Ibn Kathir (abridged, English) and al-Sa'di (Arabic). Al-Muyassar is the fallback when one of them has no text for the ayah, or under 90 characters (`MIN_SOURCE_CHARS` in `scripts/make_episodes.py`).
3. Every summary line lists its `source_ids`. `scripts/check_sources.py` fails the run if a line has no source, a source is unused, or there are fewer than 2 sources.
4. Each source stores a verbatim `excerpt` so a reviewer can compare it to the line.
5. Arabic lines drawn from an English source (and the reverse) are the channel's translations. Say so in `translation_note`.
6. Have someone qualified review each new batch before it is published.

## Layout
- `episodes/NNN.json`: one file per episode (format below)
- `scripts/check_sources.py`: the sourcing check
- `scripts/make_episodes.py`: builds new episode files from the Quran Foundation API plus hand-written summary lines (see Adding episodes)
- `scripts/render.py`: builds the 1920x1080 MP4 and the title/description text
- `.github/workflows/render.yml`: five runs a day (6 AM, 9 AM, 12 PM, 3 PM, 6 PM Riyadh time, started by `scheduler.yml`), each one a source check, render and YouTube upload of the next episode, plus a manual run button. Settings at the top: `YOUTUBE_PRIVACY` (public/unlisted/private) and `UPLOAD_TO_YOUTUBE`
- `scripts/upload_youtube.py`: uploads with the YouTube Data API using GitHub secrets
- `scripts/get_refresh_token.py`: run once on your computer to get the refresh token
- `docs/YOUTUBE_SETUP_AR.md`: Arabic setup guide for Google Cloud and the GitHub secrets
- `state/uploaded.txt`: written by `upload_youtube.py` and committed by the workflow, lists uploaded episodes so none is uploaded twice
- `state/next_episode.txt`: which episode the schedule renders next
- `.github/workflows/scheduler.yml`: the only scheduled workflow. GitHub's own timer is best effort and dropped
  most fires on 2026-12-10, so this runs every hour and starts render, names, duas or juz_amma when one has
  fewer uploads today (UTC day, counted from the bot's state commits) than slots passed. Missed
  slots are made up later the same day, never carried over, so the daily counts (5, 2, 1, 1) hold.
  It starts a run only while the last 24 hours hold 9 uploads or fewer (`CAP=10`, every playlist
  and manual runs counted): YouTube's upload limit moves, and it refused uploads with 10, 11 or 12
  before them but never with 9 or fewer. The schedule is 9 a day. When YouTube refuses one anyway
  ("uploadLimitExceeded"), the run ends green without moving its pointer or opening an issue, and
  writes `state/upload_pause_<workflow>.txt`: the scheduler starts nothing for the next 3 hours.
  A cron-job.org job starts it every hour at :07 with a fine-grained token that expires
  2027-12-10 (renew it then); GitHub's own timer stays as a backup. Inside, it uses the
  built-in `GITHUB_TOKEN` to start the other workflows
- `tests/fails_one_source.json`: an example that must fail the check

## Episode file format
```json
{
  "id": 1,
  "surah": 1, "surah_name_ar": "الفاتحة", "surah_name_en": "Al-Fatihah",
  "ayahs": "1:1",
  "ayah_text_ar": "...",
  "ayah_text_source": "where the ayah text came from",
  "translation_en": null,
  "title_ar": "...", "title_en": "...",
  "sources": [
    {"id": "muyassar", "name_ar": "...", "name_en": "...", "author": "...",
     "url": "https://quran.com/1:1/tafsirs/ar-tafsir-muyassar",
     "passage_ref": "...", "retrieved": "2026-12-09", "excerpt": "verbatim text"}
  ],
  "summary": [
    {"ar": "...", "en": "...", "source_ids": ["muyassar"]}
  ],
  "translation_note": "..."
}
```
If `translation_en` is used, also add `translation_edition` and `translation_translator`, and credit them.

## Adding episodes

Three steps, no API key needed (the Quran Foundation v4 API is public):

1. `python scripts/make_episodes.py fetch SURAH FIRST LAST` writes `drafts/S_A.json` per ayah with the Uthmani text, the Saheeh International translation and two tafsirs: al-Sa'di (Arabic) and Ibn Kathir abridged (English), with al-Muyassar replacing either one that has no text for that ayah or under 90 characters.
2. Write `drafts/S_A.lines.json` by hand: a title hook in both languages and 3 to 5 line pairs, each naming its `source_ids` and quoting the exact passages it relies on (format in the script's `LINES_EXAMPLE`).
3. `python scripts/make_episodes.py build SURAH FIRST LAST` checks every quote verbatim against the fetched text (diacritics and whitespace ignored), writes `episodes/NNN.json` with the verified quotes as the excerpts, and runs `check_sources.py`. A failed check deletes the file.

`drafts/` is ignored by git. Episode numbers continue from the highest existing file, so the schedule picks the new ones up in order.

The full batch routine (where the series stands, reading the sources, writing, building, the review with slide measurement, the change-log entry and commit) is the `episode-batch` skill in `.claude/skills/episode-batch/SKILL.md`, with its helpers in `scripts/batch_tools.py`. In Claude Code, `/episode-batch` runs it and resumes from the last episode file.

## Run it
- On GitHub: Actions, "Render and upload daily episode", Run workflow. Download the artifact (MP4 + metadata text). If the YouTube secrets are set and `UPLOAD_TO_YOUTUBE` is "true", the run also uploads it. Otherwise upload by hand in YouTube Studio.
- Locally: `pip install -r requirements.txt`, install ffmpeg, libraqm, Noto Naskh Arabic and Noto Sans, then `python scripts/check_sources.py episodes/001.json` and `python scripts/render.py episodes/001.json out`.

## Credit and licensing notes
- Put "Quran data provided by Quran Foundation." in every video or description (already done by the scripts). Developer terms: https://api-docs.quran.foundation/legal/developer-terms/
- Do not modify the Quran text. Do not rehost or redistribute the data.
- The tafsir texts belong to their publishers. Keep summaries short and always name the source and link to it.
- Open items before going public: compare each `ayah_text_ar` to the official text, confirm Quran Foundation permits monetized YouTube use in writing, and decide on a translation edition if you want one.

## Not included
Beside the MP4 and the metadata file, `render.py` writes a 1280x720 thumbnail (`episode_NNN_thumb.jpg`: the Arabic hook, surah and ayah, the lamp mark) and two subtitle files timed to the slides (`episode_NNN.ar.srt`, `episode_NNN.en.srt`). `upload_youtube.py` applies them after a successful upload, each best-effort: a failure prints a warning and never fails the run, since the video is already uploaded and recorded. The thumbnail needs a phone-verified channel; captions need the youtube.force-ssl scope.

What happens when a run fails: the state files move only in the last step, so a failed render or upload leaves `state/next_episode.txt` (or `names_next.txt`, `duas_next.txt`, `juz_amma_next.txt`) where it was and the next scheduler run retries the same item; nothing is ever skipped, but a lasting failure stalls the pipeline on that episode until it is fixed. The upload itself is retried up to three times on network errors and YouTube 500, 502, 503, 504, 429 and 408 answers, checking the resumable session between tries so a video that did arrive is never uploaded twice. Before every upload the channel's newest 100 uploads are checked for the same title, so a video from a run that died before its state was committed is recorded rather than uploaded again (to re-upload on purpose, delete or rename the old video first). The state push rebases on main and retries three times. A failed run opens a GitHub issue titled "Scheduled run failed: episode N" (or "name N", "dua N", "juz amma N", "surahs <item>"), adds a comment on each further failure, and the issue closes itself when a run for that episode succeeds. A new issue mentions the repository owner, so GitHub emails them. Every Friday before 03:00 UTC the scheduler also starts `youtube_check.yml` (`scripts/check_youtube.py`, read-only): it compares every uploaded list in `state/` with the channel (video still there, processed, recorded privacy, in its playlist, no extra or repeated playlist videos) and opens "YouTube check found problems", mentioning the owner, when something does not match; a clean run closes it.

`render.py` also writes `episode_NNN_tags.txt`, bilingual search tags for the episode (surah name, ayah reference, the two tafsirs), which `upload_youtube.py` adds to `YOUTUBE_TAGS` under YouTube's 500-character limit. `upload_youtube.py` also appends a bilingual footer to every description: the channel link (`YOUTUBE_CHANNEL_URL`, default the @TheLightMisbah URL), the playlist link when `YOUTUBE_PLAYLIST_ID` is set, and the previous episode's link read from the uploaded list.

Recitation audio comes from EveryAyah.com at render time; if that site is unreachable the render fails rather than producing a silent video. No automatic writing of summary lines: episodes 1 to 4 were written by hand from the pages cited in each source URL, and later ones with `scripts/make_episodes.py`, which fetches the texts from the API but still needs a person to write the lines. Text copied from web pages can contain errors; one Ibn Kathir page returned garbled hadith text when we read it.

## The 99 Names playlist

A second playlist, one video per name in the order of Jami' at-Tirmidhi 3507 (Allah first,
As-Sabur last): the name in Arabic with its transliteration and English rendering, one
explanation line quoted from a named tafsir, the verse where the name occurs with its
recitation and translation (or a hadith for the five names not in the Quran), and the
sources. Plan and decisions: `docs/plans/99-names-of-allah.md`; the reviewer's copy of the
99 entries: `docs/plans/99-names-review.md`.

Which episode rules apply: rules 1, 5 and 6 always. Rules 2 to 4 apply to the explanation
line with one tafsir as the minimum instead of two, enforced by `scripts/check_names.py`
(every quote verified verbatim at build, every source used). The English rendering of a name
is the channel's translation and is labelled so.

- `names/list.json`: the hand-curated 99 (verse, classification, explanation line and quotes)
- `names/NNN.json`: one built file per name; `scripts/make_names.py build` writes them
- `names/audio/`: the name clips (Wikimedia Commons set, CC BY-SA 4.0, see the plan) and
  `manifest.json` with author and licence per clip; `scripts/make_names.py fetch-audio`
  downloads them once
- `scripts/names_audio.py`: finds the name's word in its verse and fetches the Quran.com
  per-word clip at render time (fails the render if missing)
- `scripts/check_names.py`: the gate; `tests/fails_names.json` must fail it
- `scripts/render_names.py`: the MP4, metadata and thumbnail (`out/name_NNN.mp4`, `out/name_NNN_thumb.jpg`: the vocalised name, transliteration and rendering, the lamp mark; `upload_youtube.py` applies it like the episode thumbnail)
- `scripts/names_tools.py`: `measure` (slide fit with real fonts, in Docker) and `review`
- `.github/workflows/names.yml`: two runs a day at 10:30 AM and 4:30 PM Riyadh (started by `scheduler.yml`),
  in its own concurrency group; state in `state/names_next.txt` and
  `state/names_uploaded.txt`

Sound: no music. The name is heard twice on the title slide (normal, then slow), then for a
name that stands verbatim in the verse the Quran.com word clip plays before the Alafasy
recitation. Credits for the clips are on the sources slide and in every description. Since the
Commons clips are used without a CC BY release from their author, `names.yml` sets
`NAMES_VIDEO_LICENCE` and every description carries the CC BY-SA 4.0 statement.

## The Daily & Weekly Surahs playlist

A third playlist, "سور يومية وأسبوعية | Daily & Weekly Surahs" (`PLWs68PqCcLwE`): one video
each of four surahs or passages, recited in full, one slide per ayah (Uthmani text and the
Saheeh International translation of the meanings) shown for exactly as long as its
recitation, with the Bismillah first for a whole surah. No tafsir, so no writing and no gate:
the text is fetched once from the Quran Foundation API and committed.

| Item | Ayat | Title says | Source in the description |
|---|---|---|---|
| `kursi`, Ayat al-Kursi | 2:255 | before sleep | Sahih al-Bukhari 5010 |
| `mulk`, Surah al-Mulk | 67:1-30 | read every night | an-Nasa'i, al-Kubra (6/179), hasan (al-Albani, Sahih at-Targhib 1475) |
| `baqarah_end`, last two ayat of al-Baqarah | 2:285-286 | read at night | Sahih al-Bukhari 5009 |
| `kahf`, Surah al-Kahf | 18:1-110 | read every Friday | al-Hakim, al-Bayhaqi, sahih (al-Albani, Sahih al-Jami' 6470) |

The four were uploaded once, as round 1 (Abdul Rahman Al-Sudais), on 2026-12-10. The playlist
first had nightly and Friday schedules with a new reciter each time; they were removed the
same day in favour of one video per surah whose title says when it is read. The hadith texts,
references and the channel's translations live in `WHEN` in `scripts/render_surahs.py`.

- `surahs/<item>.json`: the text, written by `python scripts/make_surahs.py fetch`
- `surahs/reciters.json`: the reciters a round can pick (round N uses entry N - 1, wrapping);
  every one has every ayah on EveryAyah.com, checked with `python scripts/make_surahs.py reciters`
- `scripts/render_surahs.py ITEM ROUND OUT_DIR`: the MP4, metadata, tags and thumbnail
  (`out/surah_<item>_<RRR>.mp4`, the round zero-padded to three digits, `_thumb.jpg`: the title, the reciter, the series name, the
  lamp mark)
- `.github/workflows/surahs.yml`: manual runs only, item and round both required (round 1 is the
  live video; there is no "next round", since the playlist is one video per surah), in its own concurrency
  group, which queues up to 100 pending runs; uploaded list in `state/surahs_uploaded.txt`
  (keys like `mulk-1`), so the same round never uploads twice. A failed run opens a
  "Scheduled run failed: surahs <item>" issue that closes itself on the next success.

Left out of the reciter list on purpose: Warsh recordings (the text on screen is Hafs), mujawwad
sets (al-Kahf would run for hours), Ali Jaber (his Bismillah file opens with the isti'adha, which
the Bismillah slide does not show) and Muhammad Abdul Kareem (his first-ayah files appear to
carry the Bismillah already, so it would be heard twice). Before adding a reciter, compare the
length of their `001001`, `018001` and `067001` files with the others.

## The Duas of the Prophets and the Righteous playlist

A fourth playlist, "أدعية الأنبياء والصالحين في القرآن | Duas of the Prophets and the Righteous
in the Quran" (`PLbUMFvADpaFg`, sorted oldest first): the well-known forty "Rabbana" duas of the
Quran, recited by Mishary Rashid Alafasy, one video a day at 7:30 PM Riyadh time.

- Videos 1 to 35 are one dua each, in the order of the Quran: a title slide (the dua's opening
  words, its transliteration and who says it in the Quran), the ayah slides recited three times,
  a credits slide. The recitation comes one file per ayah, so a video is a whole ayah: 2:286
  holds three of the forty duas, 3:193, 40:7-9 and 59:10 two each. Duas said by the people of
  the Fire are left out.
- Video 36 is all 35 together, each recited once, with a timestamp per dua in the description.
- `scripts/make_duas.py fetch` writes `duas/duas.json` from the list `DUAS` (label,
  transliteration, who says it); `check` (run before every render) fails when a label's words are
  not in its ayah or a recitation file is missing on EveryAyah.com.
- `scripts/render_duas.py N OUT_DIR`: the MP4, metadata, tags and thumbnail (`out/dua_<NNN>.*`).
  Titles drop the reciter, then the surah name, when they would pass 100 characters.
- `.github/workflows/duas.yml`: one run a day (started by `scheduler.yml`) and a manual button; next video in
  `state/duas_next.txt`, uploaded list in `state/duas_uploaded.txt`. One a day because the
  schedule is 9 uploads a day in all (section on the scheduler above). After video 36 the scheduler stops starting it.

## The Juz Amma Memorization playlist

A fifth playlist, "حفظ جزء عم للمبتدئين | Juz Amma Memorization for Beginners" (`PLEl6U5x6L_8Y`): one video
per surah of Juz Amma, in the order they are usually learnt (video 1 is An-Nas,
video 37 is An-Naba), recited by Mahmoud Khalil al-Husary in his teaching recitation (Muallim,
`Husary_Muallim_128kbps` on EveryAyah.com). Each of its ayah files ends with a pause of about three
seconds for the learner to repeat.

- Slides: a title slide, the Bismillah once, every ayah three times in a row (the top corners say
  which ayah and which repetition), a silent slide announcing the whole surah, the Bismillah and the
  whole surah once, a credits slide. The description has a chapter per ayah (merged where one would
  be under YouTube's 10 s minimum) and one for the whole surah. Videos run
  from about 3.5 minutes (An-Nas) to about 31 (An-Naba).
- `scripts/make_juz_amma.py fetch` writes `juz_amma/juz_amma.json`; `check` (run before every
  render) fails on a wrong ayah count or a recitation file missing on EveryAyah.com.
- `juz_amma/audio/113005.flac`: Al-Falaq 5 repaired. Every public copy of this recording has two
  damaged frames (about 52 ms of a held sound lost); the repaired copy rebuilds them so the length
  matches, and the renderer uses it instead of the download (`REPAIRED` in `make_juz_amma.py`).
- `scripts/render_juz_amma.py N OUT_DIR`: the MP4, metadata, tags and thumbnail (`out/juz_amma_<NNN>.*`).
- `.github/workflows/juz_amma.yml`: one run a day at 8:00 PM Riyadh time (17:00 UTC, started by
  `scheduler.yml`) and a manual button; playlist `PLEl6U5x6L_8Y`, sorted oldest first. Next video in
  `state/juz_amma_next.txt`, uploaded list in `state/juz_amma_uploaded.txt`. One a day because the
  schedule is 9 uploads a day in all (section on the scheduler above). After video 37 the
  scheduler stops starting it.
- Uploaded as not made for kids (the uploader's setting for every playlist), so the titles, tags and
  series name do not say the videos are for children.
