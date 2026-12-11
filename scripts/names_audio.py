#!/usr/bin/env python3
"""Word clips for the 99 Names videos: find a name's word(s) in its verse and fetch the
Quran.com per-word recitation at render time, failing the render if any clip is missing.

Why this exists: the Quran Foundation API lists the words of a verse, and Quran.com serves a
recitation clip per word at https://audio.qurancdn.com/wbw/SSS_AAA_PPP.mp3. The API's own
"audio_url" field for a word cannot be used: it counts pause marks as words, so after a pause
mark it names files that do not exist. PPP here is the word's 1-based position among the real
words of the verse, which is how the files are actually numbered (checked for all 72 names
that appear verbatim in their verse, 2026-12-09).

Terms: the clips are Quran Foundation content, used in a video as end-user use with credit,
downloaded at render time and never committed or rehosted (same policy as fetch_recitation in
render.py for the EveryAyah recitation).

Usage (manual check): python scripts/names_audio.py 59:22 "الرحمن" out/
"""
import http.client
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_episodes import get, TASHKEEL  # noqa: E402

CDN = "https://audio.qurancdn.com/"
USER_AGENT = "tafseer-episodes/1.0 (+https://github.com/Fadwahigga/Tafseer)"
PAUSE_MARKS = "ۖۗۚۛۙۘ"
ARABIC_DIGITS = re.compile(r"[٠-٩]")


def normalize(text, dagger_alif="ا"):
    """Bare letters only: no diacritics, hamza seats and alif forms merged.

    The Uthmani script writes some long alifs as a dagger alif (خَـٰلِق for خالق) and also puts
    one where the common spelling has none (ٱلرَّحْمَـٰنُ for الرحمن), so the caller compares
    both readings of the dagger alif: as an alif and as nothing."""
    text = text.replace("ٰ", dagger_alif)
    text = TASHKEEL.sub("", text).replace("ٔ", "")  # hamza above (وَٱلْـَٔاخِرُ) is not in TASHKEEL
    for src, dst in (("ٱ", "ا"), ("أ", "ا"), ("إ", "ا"), ("آ", "ا"), ("ؤ", "ء"), ("ء", ""),
                     ("ى", "ي"), ("ـ", ""), ("ۜ", "")):
        text = text.replace(src, dst)
    return text.strip(PAUSE_MARKS + " ")


def verse_words(verse_key):
    """The real words of a verse in order (the ayah-number token dropped), from the API."""
    words = get(f"/verses/by_key/{verse_key}", words="true", word_fields="text_uthmani")["verse"]["words"]
    return [w["text_uthmani"] for w in words if not ARABIC_DIGITS.search(w.get("text_uthmani") or "")]


def _stem(name):
    """The name without its article: الرحمن -> رحمن. الله keeps its letters."""
    name = normalize(name)
    return name[2:] if name.startswith("ال") and len(name) > 4 else name


def _matches(target, word):
    """Does this verse word carry the name verbatim?

    Accepts the verse's own spelling and grammar: a joined و or ل in front (وَٱلْبَاطِنُ,
    لَمُحْىِ), the dagger alif read either way (ٱلرَّحْمَـٰنُ, ٱلْخَـٰلِقُ), the accusative
    tanween alif (حَكَمًا, رَقِيبًا) and a defective final ya (ٱلْمُتَعَالِ for المتعالي,
    وَالٍ for الوالي). Nothing else, so a related form such as خَافِضَةٌ for الخافض does not
    match; those entries are classified `verb` in names/list.json and never get a word clip."""
    stem = _stem(target)
    for reading in ("ا", ""):
        w = normalize(word, dagger_alif=reading)
        candidates = {w} | {w[len(p):] for p in ("وال", "ال", "و", "ل") if w.startswith(p)}
        for c in candidates:
            if c == stem or c == stem + "ا" or (stem.endswith("ي") and c == stem[:-1]):
                return True
    return False


def word_positions(words, name_ar):
    """1-based positions of the name's word(s) in the verse, in order, or None if any is missing.

    A compound name (مالك الملك, ذو الجلال والإكرام) must match consecutive words."""
    positions, start = [], 0
    for part in name_ar.split():
        hit = next((i for i in range(start, len(words)) if _matches(part, words[i])), None)
        if hit is None:
            return None
        positions.append(hit + 1)
        start = hit + 1
    return positions


def clip_urls(verse_key, positions):
    surah, ayah = (int(x) for x in verse_key.split(":"))
    return [f"{CDN}wbw/{surah:03d}_{ayah:03d}_{p:03d}.mp3" for p in positions]


def url_exists(url):
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status == 200
    except (urllib.error.URLError, OSError):
        return False


def download(url, path, attempts=3):
    """One file, three tries with a 5 s then 10 s wait (as render.download does for the
    recitation): one dropped connection must not cost the slot. SystemExit after the last try."""
    for attempt in range(1, attempts + 1):
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=60) as r, open(path, "wb") as f:
                f.write(r.read())
            if os.path.getsize(path) > 0:
                return
            err = "empty file"
        except (urllib.error.URLError, OSError, http.client.HTTPException) as e:
            err = e
        if attempt < attempts:
            time.sleep(5 * attempt)
    raise SystemExit(f"Could not download {url} after {attempts} tries: {err}")


def fetch_word_clips(urls, dest_dir):
    """Download the clips, join them if several, return (path, seconds).

    Any failure stops the render (SystemExit), as fetch_recitation does: a names video must
    never go out without the name being heard."""
    if not urls:
        raise SystemExit("fetch_word_clips: no clip URLs given")
    parts = []
    for url in urls:
        path = os.path.join(dest_dir, url.rsplit("/", 1)[1])
        download(url, path)
        parts.append(path)
    audio = parts[0]
    if len(parts) > 1:
        list_path = os.path.join(dest_dir, "word_list.txt")
        with open(list_path, "w") as f:
            f.write("\n".join(f"file '{os.path.abspath(p)}'" for p in parts))
        audio = os.path.join(dest_dir, "word.mp3")
        # Re-encode rather than stream-copy: the per-word MP3s carry their own timestamps and
        # a copy concat prints "non monotonically increasing dts" warnings for every join.
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                        "-i", list_path, "-c:a", "libmp3lame", "-b:a", "128k", audio], check=True)
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                            "-of", "csv=p=0", audio], check=True, capture_output=True, text=True)
    seconds = float(probe.stdout.strip())
    if seconds <= 0:
        raise SystemExit(f"Word clip has no duration: {audio}")
    return audio, seconds


def main():
    if len(sys.argv) != 4:
        print(__doc__)
        return 2
    verse_key, name_ar, out_dir = sys.argv[1], sys.argv[2], sys.argv[3]
    words = verse_words(verse_key)
    positions = word_positions(words, name_ar)
    if positions is None:
        raise SystemExit(f"{name_ar} not found as a word in {verse_key}: {' | '.join(words)}")
    urls = clip_urls(verse_key, positions)
    print(json.dumps({"words": [words[p - 1] for p in positions], "urls": urls}, ensure_ascii=False))
    os.makedirs(out_dir, exist_ok=True)
    path, seconds = fetch_word_clips(urls, out_dir)
    print(f"Wrote {path} ({seconds:.2f}s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
