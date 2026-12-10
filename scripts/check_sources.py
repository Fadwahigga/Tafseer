#!/usr/bin/env python3
"""Fail the run unless an episode file meets the sourcing rules.

Rules (all must pass):
  1. At least 2 distinct tafsir sources, each with name, author, url, passage_ref,
     retrieved date and a verbatim excerpt.
  2. Every summary line has Arabic text, English text and at least one source id,
     and every id exists in "sources".
  3. Every listed source is used by at least one summary line.
  4. The ayah text is present and the ayah reference looks like "1:1" or "1:2-4".
  5. If a translation is included it must name its edition and translator.

Usage: python scripts/check_sources.py episodes/001.json [more files]
Exit code 1 if any file fails.
"""
import json
import re
import sys

SOURCE_FIELDS = ["id", "name_ar", "name_en", "author", "url", "passage_ref", "retrieved", "excerpt"]
AYAH_RE = re.compile(r"^\d{1,3}:\d{1,3}(-\d{1,3})?$")


def check(path):
    errors = []
    with open(path, encoding="utf-8") as f:
        ep = json.load(f)

    for key in ["id", "ayahs", "ayah_text_ar", "title_ar", "title_en", "sources", "summary"]:
        if not ep.get(key):
            errors.append(f"missing field: {key}")
    if errors:
        return errors

    if not AYAH_RE.match(ep["ayahs"]):
        errors.append(f"bad ayah reference: {ep['ayahs']}")

    sources = ep["sources"]
    ids = []
    for s in sources:
        for field in SOURCE_FIELDS:
            if not str(s.get(field) or "").strip():  # null is empty, not the text "None"
                errors.append(f"source {s.get('id', '?')}: missing {field}")
        if s.get("url") and not s["url"].startswith("https://"):
            errors.append(f"source {s.get('id', '?')}: url must be https")
        ids.append(s.get("id"))
    if len(set(ids)) != len(ids):
        errors.append("duplicate source ids")
    if len(set(ids)) < 2:
        errors.append(f"needs at least 2 distinct sources, found {len(set(ids))}")

    used = set()
    for i, line in enumerate(ep["summary"], start=1):
        if not str(line.get("ar") or "").strip() or not str(line.get("en") or "").strip():
            errors.append(f"summary line {i}: needs both ar and en")
        sids = line.get("source_ids") or []
        if not sids:
            errors.append(f"summary line {i}: no source_ids")
        for sid in sids:
            if sid not in ids:
                errors.append(f"summary line {i}: unknown source id {sid}")
            used.add(sid)
    for sid in ids:
        if sid not in used:
            errors.append(f"source {sid} is listed but no summary line uses it")
    if len(used & set(ids)) < 2:
        errors.append("summary lines must draw on at least 2 different sources")

    if ep.get("translation_en"):
        for field in ["translation_edition", "translation_translator"]:
            if not ep.get(field):
                errors.append(f"translation included but {field} is missing")

    return errors


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    failed = False
    for path in sys.argv[1:]:
        errs = check(path)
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
