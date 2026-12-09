# Tafseer: daily Quran verses with sourced tafsir

A daily landscape video (1920x1080, a regular video, not a Short): the ayah text with its recitation (Mishary Rashid Alafasy, downloaded per ayah from EveryAyah.com, starting on the ayah slide and repeating until the video ends), a short Arabic and English summary of tafsir, the named sources, and the Quran Foundation credit.

## Rules for every episode
1. Explanations come only from named tafsir. Nothing in a summary line is the channel's own opinion.
2. At least 2 different tafsirs per episode. Default pair: Ibn Kathir (abridged, English) and al-Sa'di (Arabic). Al-Muyassar is the fallback when one of them has no text for the ayah.
3. Every summary line lists its `source_ids`. `scripts/check_sources.py` fails the run if a line has no source, a source is unused, or there are fewer than 2 sources.
4. Each source stores a verbatim `excerpt` so a reviewer can compare it to the line.
5. Arabic lines drawn from an English source (and the reverse) are the channel's translations. Say so in `translation_note`.
6. Have someone qualified review each new batch before it is published.

## Layout
- `episodes/NNN.json`: one file per episode (format below)
- `scripts/check_sources.py`: the sourcing check
- `scripts/render.py`: builds the 1920x1080 MP4 and the title/description text
- `.github/workflows/render.yml`: five runs a day (9 AM, 12 PM, 3 PM, 6 PM, 9 PM Riyadh time), each one a source check, render and YouTube upload of the next episode, plus a manual run button. Settings at the top: `YOUTUBE_PRIVACY` (public/unlisted/private) and `UPLOAD_TO_YOUTUBE`
- `scripts/upload_youtube.py`: uploads with the YouTube Data API using GitHub secrets
- `scripts/get_refresh_token.py`: run once on your computer to get the refresh token
- `docs/YOUTUBE_SETUP_AR.md`: Arabic setup guide for Google Cloud and the GitHub secrets
- `state/uploaded.txt`: created by the workflow, lists uploaded episodes so none is uploaded twice
- `state/next_episode.txt`: which episode the schedule renders next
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

## Run it
- On GitHub: Actions, "Render daily episode", Run workflow. Download the artifact (MP4 + metadata text). If the YouTube secrets are set and `UPLOAD_TO_YOUTUBE` is "true", the run also uploads it. Otherwise upload by hand in YouTube Studio.
- Locally: `pip install -r requirements.txt`, install ffmpeg, libraqm and Noto Naskh Arabic, then `python scripts/check_sources.py episodes/001.json` and `python scripts/render.py episodes/001.json out`.

## Credit and licensing notes
- Put "Quran data provided by Quran Foundation." in every video or description (already done by the scripts). Developer terms: https://api-docs.quran.foundation/legal/developer-terms/
- Do not modify the Quran text. Do not rehost or redistribute the data.
- The tafsir texts belong to their publishers. Keep summaries short and always name the source and link to it.
- Open items before going public: compare each `ayah_text_ar` to the official text, confirm Quran Foundation permits monetized YouTube use in writing, and decide on a translation edition if you want one.

## Not included
Recitation audio comes from EveryAyah.com at render time; if that site is unreachable the render fails rather than producing a silent video. No automatic fetching of tafsir text: the episode files were written by hand from the pages cited in each source URL. If you later add the Quran Foundation API (needs credentials), fetch and compare text in a new script rather than copying from web pages. Text copied from web pages can contain errors; one Ibn Kathir page returned garbled hadith text when we read it.
