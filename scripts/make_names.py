#!/usr/bin/env python3
"""Build the 99 Names episode files (names/NNN.json) from names/list.json plus the Quran
Foundation API (free, no key), and fetch the name clips once.

The hand-curated input is names/list.json: 99 entries in the order of Jami' at-Tirmidhi 3507,
each with the verse the name occurs in (or a hadith reference), the English rendering and one
explanation line with the exact tafsir passages it rests on. This script turns each entry into
a names/NNN.json that scripts/render_names.py can render and scripts/check_names.py gates.

  fetch [FIRST LAST]      write drafts/names_NN.json per entry with the verse text, translation
                          and the three tafsir texts, for whoever writes or revises the lines.
  build [FIRST LAST]      fetch verse, translation and tafsir texts, verify every quote verbatim
                          (diacritics and whitespace ignored), locate the name's word(s) for the
                          Quran.com word clip, copy the name clip from the audio manifest, write
                          names/NNN.json, run check_names on it and delete it on failure.
  fetch-audio             one-time download of the 98 name clips from Wikimedia Commons (set by
                          Mohammed Sadiq, CC BY-SA 4.0) into names/audio/, normalised to mono
                          AAC, plus names/audio/manifest.json. Run by hand, never in CI.

Differences from make_episodes.py, on purpose: one tafsir is enough for a names line (not two),
the same verse may serve many names (59:23 carries eight), and the name's own fetch of the
tafsirs tolerates a 404 or a short text because the verbatim quote check is what matters.
"""
import datetime
import glob
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_names  # noqa: E402
import names_audio  # noqa: E402
from make_episodes import TAFSIRS, TRANSLATION_ID, USER_AGENT, find_verbatim, get, strip_html  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIST_PATH = os.path.join(ROOT, "names", "list.json")
OUT_DIR = os.path.join(ROOT, "names")
DRAFTS_DIR = os.path.join(ROOT, "drafts")
AUDIO_DIR = os.path.join(ROOT, "names", "audio")
MANIFEST_PATH = os.path.join(AUDIO_DIR, "manifest.json")

TITLE_AR = "أسماء الله الحسنى"
TITLE_EN = "99 Names of Allah"
TRANSLATION_NOTE = (
    "The explanation line is a condensed paraphrase by the channel, written from the quoted "
    "tafsir passage and checked against it; where the line is in a language the source is not, "
    "it is the channel's translation. The English rendering of the name is the channel's "
    "translation, not a quotation."
)

# Wikimedia Commons, category "Arabic pronunciation of names of God in Islam", set uploaded by
# User:Sadiqmmm (Mohammed Sadiq) in 2014. It follows the popular list (Al-Ahad at 67, no
# "Allah"), so our numbers 2 to 67 are its 1 to 66 and our 68 to 99 are its 68 to 99.
COMMONS_API = "https://commons.wikimedia.org/w/api.php"
COMMONS_CATEGORY = "Category:Arabic pronunciation of names of God in Islam"
COMMONS_AUTHOR = "Mohammed Sadiq"
COMMONS_PAUSE_SEC = 2.0  # Commons answered HTTP 429 to a burst of five requests
ALLAH_CLIP = "https://audio.qurancdn.com/wbw/059_022_002.mp3"  # اللَّهُ in 59:22, nominative


def load_list():
    with open(LIST_PATH, encoding="utf-8") as f:
        return json.load(f)


def commons_number(n):
    """The Commons file number for our entry n (2..99); None for 1 (Allah is not in the set)."""
    if n == 1:
        return None
    return n - 1 if n <= 67 else n


def translit_key(s):
    """Loose key for comparing our transliteration with a Commons file name: no article, letters
    only, doubled letters collapsed (Al-Maajid and al-majid, Al-'Aliyy and al-ali agree)."""
    s = s.lower()
    s = re.sub(r"^(al|ar|as|ash|at|az|ad|an|adh|dhul)-", "", s)
    return re.sub(r"(.)\1+", r"\1", re.sub(r"[^a-z]", "", s))


# ---------------------------------------------------------------------------------------------
# fetch and build


def fetch_verse(key):
    """Uthmani text, surah names and the Saheeh International translation of one verse."""
    surah = int(key.split(":")[0])
    verse = get("/quran/verses/uthmani", verse_key=key)["verses"][0]["text_uthmani"]
    ch = get(f"/chapters/{surah}", language="en")["chapter"]
    tr = get(f"/quran/translations/{TRANSLATION_ID}", verse_key=key)["translations"]
    translation = strip_html(re.sub(r"<sup[^>]*>.*?</sup>", "", tr[0]["text"])) if tr else None
    return dict(key=key, surah=surah, verse=verse, surah_ar=ch["name_arabic"], surah_en=ch["name_simple"],
                translation=translation)


def fetch_tafsirs(key):
    """All three tafsir texts for a verse; a 404 is an empty text (unlike make_episodes.fetch_ayah,
    nothing here insists on two sources or a minimum length)."""
    out = {}
    for sid, info in TAFSIRS.items():
        try:
            d = get(f"/tafsirs/{info['api_id']}/by_ayah/{key}")["tafsir"]
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
            d = {}
        out[sid] = dict(text=strip_html(d.get("text") or ""), verses=sorted((d.get("verses") or {}).keys()))
    return out


def entry_range(entries, args):
    first, last = (int(args[0]), int(args[1])) if len(args) == 2 else (1, 99)
    return [e for e in entries if first <= e["n"] <= last]


def cmd_fetch(args):
    entries = entry_range(load_list()["names"], args)
    os.makedirs(DRAFTS_DIR, exist_ok=True)
    cache = {}
    for e in entries:
        tafsir_key = e["explanation"].get("source_ayah") or e["ayahs"]
        if tafsir_key not in cache:
            cache[tafsir_key] = fetch_tafsirs(tafsir_key)
        draft = dict(n=e["n"], name_ar=e["name_ar"], ayahs=e["ayahs"], tafsir_key=tafsir_key,
                     verse=fetch_verse(e["ayahs"]) if e["ayahs"] else None, tafsirs=cache[tafsir_key])
        path = os.path.join(DRAFTS_DIR, f"names_{e['n']:02d}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(draft, f, ensure_ascii=False, indent=2)
        print(f"{e['n']:2d} {e['name_ar']} -> {os.path.relpath(path, ROOT)}  "
              + ", ".join(f"{s} ({len(t['text'])} chars)" for s, t in cache[tafsir_key].items()))
    return 0


def build_sources(e, tafsir_key, tafsirs, today, previous):
    """Verify each quote verbatim and return the tafseer-shaped sources list."""
    ex = e["explanation"]
    excerpts = {sid: [] for sid in ex["source_ids"]}
    for q in ex["quotes"]:
        sid = q["source_id"]
        if sid not in excerpts:
            raise SystemExit(f"{e['n']} {e['name_ar']}: quote names {sid} but source_ids is {ex['source_ids']}")
        span = find_verbatim(q["text"], tafsirs[sid]["text"])
        if span is None:
            raise SystemExit(f"{e['n']} {e['name_ar']}: quote not found verbatim in {sid} on {tafsir_key}: "
                             f"{q['text'][:80]!r}")
        if span not in excerpts[sid]:
            excerpts[sid].append(span)
    sources = []
    for sid in ex["source_ids"]:
        if not excerpts[sid]:
            raise SystemExit(f"{e['n']} {e['name_ar']}: source {sid} listed but has no quote")
        info = TAFSIRS[sid]
        covered = ", ".join(tafsirs[sid]["verses"]) if len(tafsirs[sid]["verses"]) > 1 else tafsir_key
        excerpt = " ... ".join(excerpts[sid])
        old = next((s for s in (previous or {}).get("sources", []) if s["id"] == sid), None)
        retrieved = old["retrieved"] if old and old.get("excerpt") == excerpt else today
        sources.append({
            "id": sid, "name_ar": info["name_ar"], "name_en": info["name_en"], "author": info["author"],
            "url": f"https://quran.com/{tafsir_key}/tafsirs/{info['slug']}",
            "passage_ref": f"Quran.com tafsir resource {info['slug']}, ayah {covered}",
            "retrieved": retrieved, "excerpt": excerpt,
        })
    return sources


def titles(e):
    n = e["n"]
    title_ar = f"{e['name_ar']} | {TITLE_AR} ({n})"
    title_en = f"{e['translit']}, {e['rendering_en']} | {TITLE_EN} ({n})"
    if len(f"{title_ar} | {title_en}") > 100:  # Malik al-Mulk, Dhul-Jalali wal-Ikram
        title_en = f"{e['translit']} | {TITLE_EN} ({n})"
    return title_ar, title_en


def cmd_build(args):
    data = load_list()
    entries = entry_range(data["names"], args)
    if not os.path.exists(MANIFEST_PATH):
        raise SystemExit(f"{os.path.relpath(MANIFEST_PATH, ROOT)} is missing: run fetch-audio first")
    with open(MANIFEST_PATH, encoding="utf-8") as f:
        manifest = {int(k): v for k, v in json.load(f)["names"].items()}
    today = datetime.date.today().isoformat()
    verse_cache, tafsir_cache, words_cache = {}, {}, {}
    built = 0
    for e in entries:
        n, note = e["n"], e["ayah_note"]
        out_path = os.path.join(OUT_DIR, f"{n:03d}.json")
        previous = None
        if os.path.exists(out_path):
            with open(out_path, encoding="utf-8") as f:
                previous = json.load(f)
        tafsir_key = e["explanation"].get("source_ayah") or e["ayahs"]
        if tafsir_key not in tafsir_cache:
            tafsir_cache[tafsir_key] = fetch_tafsirs(tafsir_key)
        sources = build_sources(e, tafsir_key, tafsir_cache[tafsir_key], today, previous)

        if n not in manifest:
            raise SystemExit(f"{n} {e['name_ar']}: no entry in the audio manifest")
        title_ar, title_en = titles(e)
        ep = {
            "id": n, "name_ar": e["name_ar"], "name_ar_vocalised": e["name_ar_vocalised"],
            "translit": e["translit"], "rendering_en": e["rendering_en"],
            "ayahs": e["ayahs"], "ayah_note": note, "hadith_ref": e.get("hadith_ref"),
            "list_source": {k: data["list_source"][k] for k in ("name", "grade", "url", "note")},
            "explanation": {"ar": e["explanation"]["ar"], "en": e["explanation"]["en"],
                            "source_ids": e["explanation"]["source_ids"]},
            "sources": sources,
            "translation_note": TRANSLATION_NOTE,
            "name_audio": manifest[n],
            "word_audio": [],
            "title_ar": title_ar, "title_en": title_en,
        }
        if e["ayahs"]:
            if e["ayahs"] not in verse_cache:
                verse_cache[e["ayahs"]] = fetch_verse(e["ayahs"])
            v = verse_cache[e["ayahs"]]
            retrieved = today
            if previous and previous.get("ayah_text_ar") == v["verse"]:
                retrieved = re.sub(r".*retrieved (\d{4}-\d{2}-\d{2}).*", r"\1", previous.get("ayah_text_source", today))
            ep.update({
                "surah": v["surah"], "surah_name_ar": v["surah_ar"], "surah_name_en": v["surah_en"],
                "ayah_text_ar": v["verse"],
                "ayah_text_source": f"Quran Foundation API v4, quran/verses/uthmani, verse_key {e['ayahs']}, retrieved {retrieved}.",
                "translation_en": v["translation"],
            })
            if v["translation"]:
                ep["translation_edition"] = ep["translation_translator"] = "Saheeh International"
        if note == "name":
            if e["ayahs"] not in words_cache:
                words_cache[e["ayahs"]] = names_audio.verse_words(e["ayahs"])
            words = words_cache[e["ayahs"]]
            positions = names_audio.word_positions(words, e["name_ar"])
            if positions is None:
                raise SystemExit(f"{n} {e['name_ar']}: not found as a word in {e['ayahs']}; "
                                 f"classify it verb in names/list.json or pick another verse")
            urls = names_audio.clip_urls(e["ayahs"], positions)
            for u in urls:
                if not names_audio.url_exists(u):
                    raise SystemExit(f"{n} {e['name_ar']}: word clip missing on the CDN: {u}")
            ep["word_audio"] = [{"word": words[p - 1], "url": u} for p, u in zip(positions, urls)]

        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(ep, f, ensure_ascii=False, indent=2)
        errors = check_names.check(out_path)
        if errors:
            os.remove(out_path)
            raise SystemExit(f"{n} {e['name_ar']}: check_names failed, file removed:\n  - " + "\n  - ".join(errors))
        built += 1
        print(f"{n:2d} {e['name_ar']:<22} {note:<6} {tafsir_key:<7} {', '.join(s['id'] for s in sources):<16} "
              f"words={len(ep['word_audio'])} -> {os.path.relpath(out_path, ROOT)}")
    print(f"built {built} files")
    return 0


# ---------------------------------------------------------------------------------------------
# fetch-audio


def commons_api(**params):
    params.update(format="json")
    url = COMMONS_API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def commons_files():
    """All numbered files of the set: {number: (title, url, licence, artist)}."""
    titles, cont = [], {}
    while True:
        d = commons_api(action="query", list="categorymembers", cmtitle=COMMONS_CATEGORY, cmlimit="500",
                        cmtype="file", **cont)
        titles += [m["title"] for m in d["query"]["categorymembers"]]
        if "continue" not in d:
            break
        cont = {"cmcontinue": d["continue"]["cmcontinue"]}
    numbered = [t for t in titles if re.match(r"File:\d\d[- ].+\.ogg$", t)]
    files = {}
    for i in range(0, len(numbered), 50):
        time.sleep(COMMONS_PAUSE_SEC)
        d = commons_api(action="query", titles="|".join(numbered[i:i + 50]), prop="imageinfo",
                        iiprop="url|extmetadata", iiextmetadatafilter="LicenseShortName|Artist")
        for p in d["query"]["pages"].values():
            ii = p["imageinfo"][0]
            em = ii.get("extmetadata", {})
            artist = re.sub(r"<[^>]+>", "", em.get("Artist", {}).get("value", "")).strip()
            num = int(re.match(r"File:(\d\d)", p["title"]).group(1))
            files[num] = (p["title"], ii["url"].split("?")[0], em.get("LicenseShortName", {}).get("value", ""), artist)
    return files


def cmd_fetch_audio(args):
    data = load_list()
    os.makedirs(AUDIO_DIR, exist_ok=True)
    files = commons_files()
    today = datetime.date.today().isoformat()
    manifest = {"set": "Wikimedia Commons, Arabic pronunciation of names of God in Islam, numbered set",
                "fetched": today, "names": {}}
    for e in data["names"]:
        n = e["n"]
        if n == 1:
            manifest["names"][str(n)] = {
                "kind": "url", "clip_url": ALLAH_CLIP, "word": "ٱللَّهُ (59:22)",
                "author": "Quran.com word-by-word recitation", "licence": "Quran Foundation developer terms",
                "url": "https://quran.com/59:22",
            }
            continue
        num = commons_number(n)
        if num not in files:
            raise SystemExit(f"{n} {e['name_ar']}: Commons file {num:02d} not found in the category")
        title, url, licence, artist = files[num]
        theirs = re.sub(r"^File:\d\d[- ]", "", title)[:-4]
        if translit_key(theirs)[:3] != translit_key(e["translit"])[:3]:
            raise SystemExit(f"{n} {e['translit']}: Commons file {title} does not look like the same name; "
                             "fix commons_number or the list before continuing")
        # three contributors uploaded the set (Mohammed Sadiq 97 files, two others one each);
        # the licence must be the same for all, the author is recorded per file for the credit
        if licence != "CC BY-SA 4.0":
            raise SystemExit(f"{title}: unexpected licence {licence!r}")
        raw = os.path.join(AUDIO_DIR, f"{n:02d}.ogg")
        out = os.path.join(AUDIO_DIR, f"{n:02d}.m4a")
        if not os.path.exists(out):
            time.sleep(COMMONS_PAUSE_SEC)
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            try:
                with urllib.request.urlopen(req, timeout=60) as r, open(raw, "wb") as f:
                    f.write(r.read())
            except (urllib.error.URLError, OSError) as ex:
                raise SystemExit(f"Could not download {url}: {ex}")
            # mono AAC at one loudness, silence at both ends trimmed
            subprocess.run([
                "ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af",
                "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,"
                "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,"
                "loudnorm=I=-16:TP=-1.5:LRA=11",
                "-ac", "1", "-ar", "44100", "-c:a", "aac", "-b:a", "96k", out], check=True)
            os.remove(raw)
        manifest["names"][str(n)] = {
            "kind": "file", "file": os.path.relpath(out, ROOT), "commons_title": title,
            "author": artist or COMMONS_AUTHOR, "licence": licence,
            "url": "https://commons.wikimedia.org/wiki/" + urllib.parse.quote(title.replace(" ", "_")),
        }
        print(f"{n:2d} {e['translit']:<22} <- {title}")
    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
    print(f"wrote {os.path.relpath(MANIFEST_PATH, ROOT)} with {len(manifest['names'])} entries")
    return 0


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("fetch", "build", "fetch-audio"):
        print(__doc__)
        return 2
    cmd, args = sys.argv[1], sys.argv[2:]
    return {"fetch": cmd_fetch, "build": cmd_build, "fetch-audio": cmd_fetch_audio}[cmd](args)


if __name__ == "__main__":
    sys.exit(main())
