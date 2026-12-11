#!/usr/bin/env python3
"""Fetch the text of the "Juz Amma Memorization for Beginners" playlist from the Quran
Foundation API (free, no key).

One video per surah of Juz Amma (78 to 114), in the order they are usually learnt: video 1 is An-Nas
(114), video 37 is An-Naba (78). Writes juz_amma/juz_amma.json with the Bismillah (1:1) and the
Uthmani text and Saheeh International translation of every ayah. The file is committed, so a render
needs the network only for the recitation.

The recitation is al-Husary's teaching recitation (Muallim) on EveryAyah.com: slow and clear, and
every file ends with a pause of about three seconds for the learner to repeat the ayah. `check`
(run by `fetch`) fails when a surah's ayah count is wrong or when one of its recitation files is
missing.

Usage: python scripts/make_juz_amma.py fetch
       python scripts/make_juz_amma.py check
"""
import concurrent.futures
import datetime
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_episodes import TRANSLATION_ID, get  # noqa: E402
from make_surahs import clean, has_file  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "juz_amma", "juz_amma.json")
# No brackets or bars in the Arabic: the Arabic font has no glyph for them and draws a box.
RECITER = dict(folder="Husary_Muallim_128kbps", name_ar="محمود خليل الحصري، المصحف المعلم",
               name_en="Mahmoud Khalil Al-Husary, teaching recitation")
FIRST_SURAH, LAST_SURAH = 78, 114
# The API spells these names as the mushaf does (النبإ, الإنفطار, الإنشقاق); titles, thumbnails and
# slides use the spelling people search for (decided 2026-12-11). The ayah text is never changed.
COMMON_NAME_AR = {78: "النبأ", 82: "الانفطار", 84: "الانشقاق"}
COUNT = LAST_SURAH - FIRST_SURAH + 1  # 37 videos
# Ayat whose EveryAyah file is damaged, with the repaired copy the renderer uses instead.
# 113:5: two frames at 2.8 s have overwritten headers and 70 bytes missing, so about 52 ms of a
# held sound is lost; every public copy has the same damage (EveryAyah, its quranicaudio mirror,
# the Quran Foundation full-surah file, QuranPro on archive.org). The repair is the same recording
# with those 2304 samples rebuilt by continuing the sound before the cut, crossfaded at both
# ends, so its length matches the original 8.960 s (decided 2026-12-11).
REPAIRED = {"113:5": os.path.join(ROOT, "juz_amma", "audio", "113005.flac")}


def surah_of(n):
    """Video n (1 to 37) is surah 115 - n: An-Nas first, An-Naba last."""
    return LAST_SURAH + 1 - n


def fetch():
    b = get("/quran/verses/uthmani", verse_key="1:1")["verses"][0]["text_uthmani"].strip()
    bt = clean(get(f"/quran/translations/{TRANSLATION_ID}", verse_key="1:1")["translations"][0]["text"])
    out = []
    for n in range(1, COUNT + 1):
        surah = surah_of(n)
        verses = [v["text_uthmani"].strip() for v in get("/quran/verses/uthmani", chapter_number=surah)["verses"]]
        tr = get(f"/quran/translations/{TRANSLATION_ID}", chapter_number=surah)["translations"]
        if len(tr) != len(verses):  # the chapter translation comes back in verse order without keys
            raise SystemExit(f"surah {surah}: {len(verses)} verses but {len(tr)} translations")
        ch = get(f"/chapters/{surah}", language="en")["chapter"]
        ayahs = [dict(key=f"{surah}:{i}", text_ar=v, translation_en=clean(t["text"]))
                 for i, (v, t) in enumerate(zip(verses, tr), start=1)]
        for a in ayahs:
            if not a["text_ar"] or not a["translation_en"]:
                raise SystemExit(f"surah {surah}: empty text for {a['key']}")
        out.append(dict(n=n, surah=surah, verses_count=ch["verses_count"], surah_name_ar=COMMON_NAME_AR.get(surah, ch["name_arabic"]),
                        surah_name_en=ch["name_simple"], meaning_en=ch["translated_name"]["name"], ayahs=ayahs))
        print(f"video {n}: surah {surah} {ch['name_simple']}, {len(ayahs)} ayat")
    data = dict(translation_edition="Saheeh International", reciter=RECITER,
                text_source=f"Quran Foundation API v4, quran/verses/uthmani and quran/translations/{TRANSLATION_ID}, "
                            f"retrieved {datetime.date.today().isoformat()}",
                basmala=dict(key="1:1", text_ar=b, translation_en=bt, basmala=True),
                surahs=out)
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"Wrote {PATH}: {len(out)} surahs, {sum(len(s['ayahs']) for s in out)} ayat")


def check():
    with open(PATH, encoding="utf-8") as f:
        data = json.load(f)
    bad = 0
    if [s["surah"] for s in data["surahs"]] != [surah_of(n) for n in range(1, COUNT + 1)]:
        print(f"WRONG SURAH LIST: expected {LAST_SURAH} down to {FIRST_SURAH}")
        bad += 1
    for s in data["surahs"]:
        if len(s["ayahs"]) != s["verses_count"]:
            print(f"WRONG AYAH COUNT: surah {s['surah']} has {len(s['ayahs'])} of {s['verses_count']}")
            bad += 1
    keys = [(1, 1)] + [tuple(int(x) for x in a["key"].split(":")) for s in data["surahs"] for a in s["ayahs"]]
    folder = data["reciter"]["folder"]
    with concurrent.futures.ThreadPoolExecutor(16) as ex:
        found = list(ex.map(lambda k: has_file(folder, *k), keys))
    for (s, a), ok in zip(keys, found):
        if not ok:
            print(f"MISSING RECITATION: {folder} {s}:{a}")
            bad += 1
    for key, path in REPAIRED.items():
        if not os.path.exists(path):
            print(f"MISSING REPAIRED RECITATION: {key} {path}")
            bad += 1
    print(f"{len(data['surahs'])} surahs, {len(keys)} recitation files checked; {bad} problem(s)")
    return 1 if bad else 0


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("fetch", "check"):
        print(__doc__)
        return 2
    if sys.argv[1] == "fetch":
        fetch()
    return check()


if __name__ == "__main__":
    sys.exit(main())
