#!/usr/bin/env python3
"""Fetch the text of the Daily & Weekly Surahs playlist from the Quran Foundation API (free, no key).

For each item in ITEMS writes surahs/<key>.json with the Uthmani text and the Saheeh International
translation of every ayah, plus the Bismillah (1:1) for the items that are whole surahs. The files
are committed, so a render needs the network only for the recitation.

The reciters rotate per upload; their list is surahs/reciters.json, edited by hand. Every reciter in
it must have every ayah of every item on EveryAyah.com: `python scripts/make_surahs.py reciters`
checks that over the network.

Usage: python scripts/make_surahs.py fetch
       python scripts/make_surahs.py reciters
"""
import concurrent.futures
import datetime
import json
import os
import re
import sys
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_episodes import TRANSLATION_ID, USER_AGENT, get, strip_html  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, "surahs")

# key: (surah, first ayah, last ayah, whole surah (so it opens with the Bismillah), titles)
ITEMS = {
    "kahf": dict(surah=18, first=1, last=110, basmala=True,
                 title_ar="سورة الكهف", title_en="Surah Al-Kahf", every="Friday"),
    "mulk": dict(surah=67, first=1, last=30, basmala=True,
                 title_ar="سورة الملك", title_en="Surah Al-Mulk", every="night"),
    "kursi": dict(surah=2, first=255, last=255, basmala=False,
                  title_ar="آية الكرسي", title_en="Ayat al-Kursi", every="night"),
    "baqarah_end": dict(surah=2, first=285, last=286, basmala=False,
                        title_ar="خواتيم سورة البقرة", title_en="Last Two Ayat of Al-Baqarah", every="night"),
}


def clean(text):
    return strip_html(re.sub(r"<sup[^>]*>.*?</sup>", "", text)).strip()


def fetch_item(key, it):
    surah = it["surah"]
    verses = {v["verse_key"]: v["text_uthmani"].strip()
              for v in get("/quran/verses/uthmani", chapter_number=surah)["verses"]}
    keys = [f"{surah}:{a}" for a in range(it["first"], it["last"] + 1)]
    # the chapter translation comes back in verse order without keys; it must match the verse count
    tr = get(f"/quran/translations/{TRANSLATION_ID}", chapter_number=surah)["translations"]
    if len(tr) != len(verses):
        raise SystemExit(f"{key}: {len(verses)} verses but {len(tr)} translations")
    tr = {f"{surah}:{i}": clean(t["text"]) for i, t in enumerate(tr, start=1)}
    ch = get(f"/chapters/{surah}", language="en")["chapter"]
    ayahs = [dict(key=k, text_ar=verses[k], translation_en=tr[k]) for k in keys]
    if it["basmala"]:
        b = get("/quran/verses/uthmani", verse_key="1:1")["verses"][0]["text_uthmani"].strip()
        bt = clean(get(f"/quran/translations/{TRANSLATION_ID}", verse_key="1:1")["translations"][0]["text"])
        ayahs.insert(0, dict(key="1:1", text_ar=b, translation_en=bt, basmala=True))
    for a in ayahs:
        if not a["text_ar"] or not a["translation_en"]:
            raise SystemExit(f"{key}: empty text for {a['key']}")
    out = dict(key=key, **it, surah_name_ar=ch["name_arabic"], surah_name_en=ch["name_simple"],
               translation_edition="Saheeh International",
               text_source=f"Quran Foundation API v4, quran/verses/uthmani and quran/translations/{TRANSLATION_ID}, "
                           f"retrieved {datetime.date.today().isoformat()}",
               ayahs=ayahs)
    path = os.path.join(DIR, f"{key}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"Wrote {path}: {len(ayahs)} slides ({keys[0]} to {keys[-1]}{', with the Bismillah' if it['basmala'] else ''})")


def audio_keys():
    keys = {(1, 1)}
    for it in ITEMS.values():
        keys |= {(it["surah"], a) for a in range(it["first"], it["last"] + 1)}
    return sorted(keys)


def has_file(folder, surah, ayah):
    url = f"https://everyayah.com/data/{folder}/{surah:03d}{ayah:03d}.mp3"
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return int(r.headers.get("Content-Length") or 0) > 1000
    except (urllib.error.URLError, OSError):
        return False


def cmd_reciters():
    with open(os.path.join(DIR, "reciters.json"), encoding="utf-8") as f:
        reciters = json.load(f)
    keys, bad = audio_keys(), 0
    with concurrent.futures.ThreadPoolExecutor(16) as ex:
        for r in reciters:
            found = list(ex.map(lambda k: has_file(r["folder"], *k), keys))
            missing = [f"{s}:{a}" for (s, a), ok in zip(keys, found) if not ok]
            bad += bool(missing)
            print(f"{'OK  ' if not missing else 'MISSING'} {r['folder']}" + (f": {missing[:8]}" if missing else ""))
    print(f"{len(reciters)} reciters, {len(keys)} files each; {bad} with missing files")
    return 1 if bad else 0


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("fetch", "reciters"):
        print(__doc__)
        return 2
    if sys.argv[1] == "reciters":
        return cmd_reciters()
    os.makedirs(DIR, exist_ok=True)
    for key, it in ITEMS.items():
        fetch_item(key, it)
    return 0


if __name__ == "__main__":
    sys.exit(main())
