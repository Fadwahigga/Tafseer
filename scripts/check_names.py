#!/usr/bin/env python3
"""Fail the run unless a 99 Names episode file (names/NNN.json) meets the rules.

The names playlist has its own gate, separate from check_sources.py, because a names video
has one sourced explanation line (one tafsir is the minimum, not two) plus fields the
tafseer episodes do not have: the name, its audio, the verse classification, a hadith
reference for names that are not in the Quran. Rules (all must pass):

  1. The name fields: id, name_ar, name_ar_vocalised, translit, rendering_en, titles.
  2. ayah_note is name, verb or hadith. name/verb entries carry a single verse "S:A" with
     its text, surah number and surah names; hadith entries carry a complete hadith_ref
     (collection, number, grade, short verbatim text in both languages, https url).
  3. The explanation line has Arabic and English text within the slide limits and at least
     one source; every source has the check_sources fields and is used; every used id exists.
  4. Grades are real grades (Sahih, Hasan or Da'if, optionally with the grader in brackets),
     never a note to the reviewer, because the grade is printed on the sources slide.
  5. Audio: name_audio is a committed clip (kind "file", present, not empty, at most 8 s)
     or a Quran.com clip URL (kind "url"); name entries also carry word_audio URLs on
     audio.qurancdn.com; verb and hadith entries carry none.
  6. The combined title fits YouTube's 100 characters and no title ends with a period; no
     text field contains an em dash.
  7. id matches the file name.

Usage: python scripts/check_names.py names/001.json [more files]
       python scripts/check_names.py --verify-text names/*.json   (also re-fetches each verse)
Exit code 1 if any file fails.
"""
import json
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_sources import SOURCE_FIELDS  # noqa: E402

AYAH_RE = re.compile(r"^\d{1,3}:\d{1,3}$")
# A grade, optionally with the grader in brackets ("Da'if (al-Albani)"), or several graders
# joined by ", ". The bracket may hold only a grader from GRADERS: the grade is printed on the
# sources slide, and no pattern tells a name from a note such as "grade to confirm on
# sunnah.com" or "TO CONFIRM" or "Check". A new grader is added here, spelled as on the slide.
GRADERS = ("al-Albani", "al-Bukhari", "Muslim", "at-Tirmidhi", "Abu Dawud", "an-Nasa'i",
           "Ibn Majah", "Ibn Hibban", "al-Hakim", "adh-Dhahabi", "an-Nawawi", "Ibn Hajar",
           "al-Haythami", "Ahmad Shakir", "Shu'ayb al-Arna'ut", "Darussalam", "Zubair Ali Za'i")
_GRADER = "|".join(re.escape(g) for g in GRADERS)
GRADE_RE = re.compile(rf"^(Sahih|Hasan|Da'if)( \((?:{_GRADER})(?:, (?:{_GRADER}))*\))?$")
NOTES = ("name", "verb", "hadith")
HADITH_FIELDS = ("collection", "number", "grade", "text_ar", "text_en", "url")
AUDIO_FIELDS = ("kind", "author", "licence", "url")
WORD_CLIP_HOST = "https://audio.qurancdn.com/"
MAX_CLIP_SEC = 8.0
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _text(v):
    return str(v or "").strip()


def clip_seconds(path):
    """Duration via ffprobe; None when ffprobe is not installed (reported as an error)."""
    if not shutil.which("ffprobe"):
        return None
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", path], capture_output=True, text=True)
    try:
        return float(out.stdout.strip())
    except ValueError:
        return 0.0


def check(path, verify_text=False):
    errors = []
    with open(path, encoding="utf-8") as f:
        ep = json.load(f)

    for key in ("id", "name_ar", "name_ar_vocalised", "translit", "rendering_en", "title_ar",
                "title_en", "ayah_note", "list_source", "explanation", "sources", "name_audio"):
        if not ep.get(key):
            errors.append(f"missing field: {key}")
    if errors:
        return errors

    stem = os.path.splitext(os.path.basename(path))[0]
    if not stem.isdigit() or int(stem) != ep["id"]:
        errors.append(f"id {ep['id']} does not match file name {stem}")

    note = ep["ayah_note"]
    if note not in NOTES:
        errors.append(f"ayah_note must be one of {NOTES}, got {note!r}")

    if note in ("name", "verb"):
        if not AYAH_RE.match(_text(ep.get("ayahs"))):
            errors.append(f"bad ayah reference: {ep.get('ayahs')!r}")
        for key in ("ayah_text_ar", "surah", "surah_name_ar", "surah_name_en"):
            if not ep.get(key):
                errors.append(f"missing field for a verse entry: {key}")
        if ep.get("translation_en"):
            for key in ("translation_edition", "translation_translator"):
                if not ep.get(key):
                    errors.append(f"translation included but {key} is missing")
        if ep.get("hadith_ref"):
            errors.append("a verse entry must not carry hadith_ref")
    if note == "hadith":
        if ep.get("ayahs"):
            errors.append("a hadith entry must not carry ayahs")
        h = ep.get("hadith_ref") or {}
        for key in HADITH_FIELDS:
            if not _text(h.get(key)):
                errors.append(f"hadith_ref: missing {key}")
        if h and not _text(h.get("url")).startswith("https://"):
            errors.append("hadith_ref: url must be https")
        if len(_text(h.get("text_ar")).split()) > 40:
            errors.append("hadith_ref: text_ar over 40 words")
        if len(_text(h.get("text_en")).split()) > 60:
            errors.append("hadith_ref: text_en over 60 words")
        if h.get("grade") and not GRADE_RE.match(_text(h["grade"])):
            errors.append(f"hadith_ref: grade is not a grade: {h['grade']!r}")

    ls = ep["list_source"]
    for key in ("name", "grade", "url"):
        if not _text(ls.get(key)):
            errors.append(f"list_source: missing {key}")
    if ls.get("grade") and not GRADE_RE.match(_text(ls["grade"])):
        errors.append(f"list_source: grade is not a grade: {ls['grade']!r}")

    ex = ep["explanation"]
    for key in ("ar", "en"):
        if not _text(ex.get(key)):
            errors.append(f"explanation: missing {key}")
    if len(_text(ex.get("ar")).split()) > 30 or len(_text(ex.get("ar"))) > 185:
        errors.append("explanation: Arabic line over 30 words or 185 characters")
    if len(_text(ex.get("en")).split()) > 50 or len(_text(ex.get("en"))) > 250:
        errors.append("explanation: English line over 50 words or 250 characters")
    sids = ex.get("source_ids") or []
    if not sids:
        errors.append("explanation: no source_ids")
    ids = []
    for s in ep["sources"]:
        for field in SOURCE_FIELDS:
            if not _text(s.get(field)):
                errors.append(f"source {s.get('id', '?')}: missing {field}")
        if s.get("url") and not s["url"].startswith("https://"):
            errors.append(f"source {s.get('id', '?')}: url must be https")
        ids.append(s.get("id"))
    if len(set(ids)) != len(ids):
        errors.append("duplicate source ids")
    for sid in sids:
        if sid not in ids:
            errors.append(f"explanation: unknown source id {sid}")
    for sid in ids:
        if sid not in sids:
            errors.append(f"source {sid} is listed but the explanation does not use it")

    na = ep["name_audio"]
    for key in AUDIO_FIELDS:
        if not _text(na.get(key)):
            errors.append(f"name_audio: missing {key}")
    kind = na.get("kind")
    if kind == "file":
        file_path = os.path.join(ROOT, _text(na.get("file")))
        if not na.get("file") or not os.path.exists(file_path):
            errors.append(f"name_audio: clip file missing: {na.get('file')!r}")
        elif os.path.getsize(file_path) == 0:
            errors.append(f"name_audio: clip file is empty: {na['file']}")
        else:
            sec = clip_seconds(file_path)
            if sec is None:
                errors.append("name_audio: ffprobe not installed, cannot check clip duration")
            elif sec <= 0 or sec > MAX_CLIP_SEC:
                errors.append(f"name_audio: clip duration {sec:.2f}s outside (0, {MAX_CLIP_SEC}]")
    elif kind == "url":
        if not _text(na.get("clip_url")).startswith(WORD_CLIP_HOST):
            errors.append(f"name_audio: clip_url must be on {WORD_CLIP_HOST}")
    else:
        errors.append(f"name_audio: kind must be file or url, got {kind!r}")

    wa = ep.get("word_audio") or []
    if note == "name":
        if not wa:
            errors.append("a verbatim name must carry word_audio")
        for w in wa:
            if not _text(w.get("url")).startswith(WORD_CLIP_HOST) or not _text(w.get("word")):
                errors.append(f"word_audio: bad entry {w!r}")
    elif wa:
        errors.append(f"a {note} entry must not carry word_audio")

    title = f"{ep['title_ar']} | {ep['title_en']}"
    if len(title) > 100:
        errors.append(f"combined title is {len(title)} characters, over 100")
    for key in ("title_ar", "title_en"):
        if _text(ep[key]).endswith("."):
            errors.append(f"{key} ends with a period")

    def walk(v, where):
        if isinstance(v, str):
            if "—" in v:  # em dash, never used in this channel's text
                errors.append(f"em dash in {where}")
        elif isinstance(v, dict):
            for k, x in v.items():
                walk(x, f"{where}.{k}")
        elif isinstance(v, list):
            for i, x in enumerate(v):
                walk(x, f"{where}[{i}]")
    walk(ep, "file")

    if verify_text and note in ("name", "verb") and not errors:
        from make_episodes import get  # noqa: E402  (network only when asked)
        live = get("/quran/verses/uthmani", verse_key=ep["ayahs"])["verses"][0]["text_uthmani"]
        if live != ep["ayah_text_ar"]:
            errors.append(f"ayah_text_ar differs from the API text for {ep['ayahs']}")

    return errors


def main():
    args = sys.argv[1:]
    verify_text = "--verify-text" in args
    files = [a for a in args if a != "--verify-text"]
    if not files:
        print(__doc__)
        return 2
    failed = False
    for path in files:
        errs = check(path, verify_text=verify_text)
        if errs:
            failed = True
            print(f"FAIL {path}")
            for e in errs:
                print(f"  - {e}")
        else:
            print(f"OK   {path}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
