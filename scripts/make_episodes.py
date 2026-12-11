#!/usr/bin/env python3
"""Build episode files from the Quran Foundation API (free, no key) plus hand-written lines.

Step 1, fetch:  python scripts/make_episodes.py fetch SURAH FIRST_AYAH LAST_AYAH
  For each ayah writes drafts/S_A.json with the Uthmani text, surah names, the Saheeh
  International translation and two tafsirs (al-Sa'di in Arabic and Ibn Kathir abridged in
  English; al-Muyassar replaces either one that has no text for the ayah).

Step 2, write:  create drafts/S_A.lines.json by hand (see LINES_EXAMPLE below): 3 to 5 short
  Arabic and English line pairs condensing the two tafsirs, each naming its sources and
  quoting the exact source passages it relies on.

Step 3, build:  python scripts/make_episodes.py build SURAH FIRST_AYAH LAST_AYAH
  Verifies every quote verbatim against the fetched source text (ignoring diacritics and
  whitespace), writes episodes/NNN.json, runs scripts/check_sources.py on it, and deletes
  the file if anything fails. Episode numbers continue from the highest existing file.
"""
import datetime
import glob
import html
import json
import os
import re
import sys
import urllib.parse
import urllib.error
import urllib.request
from html.parser import HTMLParser

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_sources  # noqa: E402

API = "https://api.quran.com/api/v4"
USER_AGENT = "tafseer-episodes/1.0 (+https://github.com/Fadwahigga/Tafseer)"
TRANSLATION_ID = 20  # Saheeh International
PRIMARY = ["saadi", "ibn_kathir"]
FALLBACK = "muyassar"
TAFSIRS = {
    "saadi": dict(api_id=91, slug="ar-tafseer-al-saddi", name_ar="تفسير السعدي",
                  name_en="Tafsir al-Sa'di (Arabic)", author="Abd al-Rahman al-Sa'di"),
    "ibn_kathir": dict(api_id=169, slug="en-tafisr-ibn-kathir", name_ar="تفسير ابن كثير، مختصر",
                       name_en="Tafsir Ibn Kathir (abridged, English)", author="Hafiz Ibn Kathir"),
    "muyassar": dict(api_id=16, slug="ar-tafsir-muyassar", name_ar="التفسير الميسر",
                     name_en="Al-Tafsir al-Muyassar", author="King Fahd Complex"),
}
MIN_SOURCE_CHARS = 90

LINES_EXAMPLE = {
    "hook_ar": "طلب الهداية", "hook_en": "Asking for guidance",
    "lines": [{"ar": "...", "en": "...", "source_ids": ["saadi"],
               "quotes": [{"source_id": "saadi", "text": "exact passage from the source"}]}],
}

TRANSLATION_NOTE = ("The summary lines are condensed paraphrases by the channel, written from the quoted "
                    "source passages and checked against them. Arabic lines drawn from an English "
                    "source and English lines drawn from an Arabic source are the channel's "
                    "translations, not the sources' own wording.")


def get(path, **params):
    url = API + path + ("?" + urllib.parse.urlencode(params) if params else "")
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


class _Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag in ("p", "h1", "h2", "h3", "br", "div", "li"):
            self.parts.append("\n")

    def handle_data(self, data):
        self.parts.append(data)


def strip_html(text):
    p = _Text()
    p.feed(text)
    out = html.unescape("".join(p.parts))
    out = re.sub(r"[ \t]+", " ", out)
    return re.sub(r"\n\s*\n+", "\n", out).strip()


TASHKEEL = re.compile(r"[ً-ْٰـۖ-ۭ]")


def normalize_map(text):
    """Return (normalized string, list mapping each normalized char to its index in text)."""
    norm, idx, prev_space = [], [], False
    for i, ch in enumerate(text):
        if TASHKEEL.match(ch):
            continue
        if ch.isspace():
            if prev_space or not norm:
                continue
            norm.append(" "); idx.append(i); prev_space = True
        else:
            norm.append(ch); idx.append(i); prev_space = False
    return "".join(norm), idx


def find_verbatim(quote, source):
    """Locate quote in source ignoring diacritics and whitespace runs; return the original span."""
    nq, _ = normalize_map(quote)
    ns, idx = normalize_map(source)
    nq = nq.strip()
    pos = ns.find(nq)
    if not nq or pos < 0:
        return None
    return source[idx[pos]: idx[pos + len(nq) - 1] + 1]


def fetch_ayah(surah, ayah):
    key = f"{surah}:{ayah}"
    verse = get("/quran/verses/uthmani", verse_key=key)["verses"][0]["text_uthmani"]
    ch = get(f"/chapters/{surah}", language="en")["chapter"]
    tr = get(f"/quran/translations/{TRANSLATION_ID}", verse_key=key)["translations"]
    translation = strip_html(re.sub(r"<sup[^>]*>.*?</sup>", "", tr[0]["text"])) if tr else None
    sources = {}
    for sid, info in TAFSIRS.items():
        try:
            d = get(f"/tafsirs/{info['api_id']}/by_ayah/{key}")["tafsir"]
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
            d = {}  # no entry for this ayah (e.g. al-Sa'di on 2:107); the fallback source covers it
        sources[sid] = dict(text=strip_html(d.get("text") or ""), verses=sorted(d.get("verses", {}), key=lambda k: int(k.split(":")[1])))  # 2:99 before 2:100
    chosen = []
    for sid in PRIMARY:
        chosen.append(sid if len(sources[sid]["text"]) >= MIN_SOURCE_CHARS else FALLBACK)
    chosen = list(dict.fromkeys(chosen))
    if len(chosen) < 2 or any(len(sources[s]["text"]) < MIN_SOURCE_CHARS for s in chosen):
        raise SystemExit(f"{key}: fewer than 2 tafsirs with text (lengths: "
                         + ", ".join(f"{s}={len(sources[s]['text'])}" for s in sources) + ")")
    return dict(key=key, surah=surah, ayah=ayah, verse=verse, surah_ar=ch["name_arabic"],
                surah_en=ch["name_simple"], translation=translation,
                sources={s: sources[s] for s in chosen})


def build_episode(ep_id, data, out, today):
    key, ids = data["key"], list(data["sources"])
    excerpts = {sid: [] for sid in ids}
    summary = []
    for n, line in enumerate(out["lines"], start=1):
        if not set(line["source_ids"]) <= set(ids):
            raise SystemExit(f"{key}: line {n} names an unknown source {line['source_ids']}")
        quoted = set()
        for q in line["quotes"]:
            sid = q["source_id"]
            if sid not in line["source_ids"]:
                raise SystemExit(f"{key}: line {n} quotes {sid} but does not list it")
            span = find_verbatim(q["text"], data["sources"][sid]["text"])
            if span is None:
                raise SystemExit(f"{key}: line {n} quote not found verbatim in {sid}: {q['text'][:80]!r}")
            quoted.add(sid)
            if span not in excerpts[sid]:
                excerpts[sid].append(span)
        if quoted != set(line["source_ids"]):
            raise SystemExit(f"{key}: line {n} lists {line['source_ids']} but quotes only {sorted(quoted)}")
        summary.append({"ar": line["ar"].strip(), "en": line["en"].strip(), "source_ids": line["source_ids"]})
    sources = []
    for sid in ids:
        info, s = TAFSIRS[sid], data["sources"][sid]
        covered = ", ".join(s["verses"]) if len(s["verses"]) > 1 else key
        sources.append({
            "id": sid, "name_ar": info["name_ar"], "name_en": info["name_en"], "author": info["author"],
            "url": f"https://quran.com/{key}/tafsirs/{info['slug']}",
            "passage_ref": f"Quran.com tafsir resource {info['slug']}, ayah {covered}",
            "retrieved": today, "excerpt": " ... ".join(excerpts[sid]),
        })
    ep = {
        "id": ep_id, "surah": data["surah"], "surah_name_ar": data["surah_ar"], "surah_name_en": data["surah_en"],
        "ayahs": key, "ayah_text_ar": data["verse"],
        "ayah_text_source": f"Quran Foundation API v4, quran/verses/uthmani, verse_key {key}, retrieved {today}.",
        "translation_en": data["translation"], "translation_edition": "Saheeh International",
        "translation_translator": "Saheeh International",
        "title_ar": f"{out['hook_ar'].strip()} | تفسير {data['surah_ar']} ({data['ayah']})",
        "title_en": f"{out['hook_en'].strip()} | Tafsir of {data['surah_en']} ({data['ayah']})",
        "sources": sources, "summary": summary, "translation_note": TRANSLATION_NOTE,
    }
    if not data["translation"]:
        for k in ("translation_edition", "translation_translator"):
            del ep[k]
    return ep


def main():
    if len(sys.argv) != 5 or sys.argv[1] not in ("fetch", "build"):
        print(__doc__)
        return 2
    cmd = sys.argv[1]
    surah, first, last = (int(a) for a in sys.argv[2:5])
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    ep_dir, drafts = os.path.join(root, "episodes"), os.path.join(root, "drafts")
    os.makedirs(drafts, exist_ok=True)
    existing = [json.load(open(p, encoding="utf-8")) for p in glob.glob(os.path.join(ep_dir, "*.json"))]
    done = {e["ayahs"] for e in existing}
    next_id = max([e["id"] for e in existing], default=0) + 1
    today = datetime.date.today().isoformat()
    for ayah in range(first, last + 1):
        key = f"{surah}:{ayah}"
        if key in done:
            print(f"skip {key}: already an episode")
            continue
        draft = os.path.join(drafts, f"{surah}_{ayah}.json")
        if cmd == "fetch":
            data = fetch_ayah(surah, ayah)
            with open(draft, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"{key} -> {os.path.relpath(draft, root)}  sources: " + ", ".join(
                f"{s} ({len(d['text'])} chars)" for s, d in data["sources"].items()))
            continue
        lines_path = os.path.join(drafts, f"{surah}_{ayah}.lines.json")
        if not os.path.exists(draft) or not os.path.exists(lines_path):
            raise SystemExit(f"{key}: need both {os.path.relpath(draft, root)} and "
                             f"{os.path.relpath(lines_path, root)} (run fetch, then write the lines)")
        with open(draft, encoding="utf-8") as f:
            data = json.load(f)
        with open(lines_path, encoding="utf-8") as f:
            out = json.load(f)
        if not 3 <= len(out.get("lines", [])) <= 5:
            raise SystemExit(f"{key}: lines file must have 3 to 5 lines")
        ep = build_episode(next_id, data, out, today)
        path = os.path.join(ep_dir, f"{next_id:03d}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(ep, f, ensure_ascii=False, indent=2)
            f.write("\n")
        errs = check_sources.check(path)
        if errs:
            os.remove(path)
            raise SystemExit(f"{key}: failed check_sources, file removed:\n  " + "\n  ".join(errs))
        print(f"wrote {os.path.relpath(path, root)}  {key}  {len(ep['summary'])} lines")
        next_id += 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
