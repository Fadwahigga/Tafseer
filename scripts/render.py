#!/usr/bin/env python3
"""Render one episode to a landscape MP4 (1920x1080, a regular video, not a Short), a metadata text
file, a 1280x720 thumbnail and Arabic and English subtitle files (.srt) timed to the slides.

Needs: Pillow with libraqm (for Arabic shaping), ffmpeg with ffprobe, a Noto Naskh Arabic
font, and network access to download the ayah recitation from EveryAyah.com.
The recitation (Mishary Rashid Alafasy) starts on the ayah slide and repeats, with a one
second pause between repeats, until the video ends; only the title slide is silent.

Usage: python scripts/render.py episodes/001.json out/
"""
import http.client
import json
import os
import subprocess
import sys
import textwrap
import time
import unicodedata
import urllib.error
import urllib.request

from PIL import Image, ImageDraw, ImageFont, features

W, H = 1920, 1080
BG = (14, 38, 33)
GOLD = (222, 190, 120)
WHITE = (245, 242, 232)
MUTED = (170, 190, 182)

CREDIT_EN = "Quran data provided by Quran Foundation."
CREDIT_AR = "بيانات القرآن مقدمة من مؤسسة القرآن."
RECITER_ID = "Alafasy_128kbps"  # folder name on EveryAyah.com
RECITATION_CREDIT_EN = "Recitation: Mishary Rashid Alafasy (EveryAyah.com)"
TITLE_SEC = 3.0
DOWNLOAD_ATTEMPTS = 3
# upload_youtube.py adds a footer of up to about 250 bytes and then cuts the end of the
# description at 4900, which would take the sources and credits; stay under it here
MAX_DESCRIPTION_BYTES = 4600

ARABIC_FONTS = [
    "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",
    "/usr/share/fonts/opentype/noto/NotoNaskhArabic-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
]
LATIN_FONTS = [
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]


def pick(paths):
    for p in paths:
        if os.path.exists(p):
            return p
    raise SystemExit(f"No font found among: {paths}")


AR_FONT = pick(ARABIC_FONTS)
EN_FONT = pick(LATIN_FONTS)


def font(path, size):
    return ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)


def wrap_arabic(draw, text, fnt, max_w):
    """Greedy word wrap measured with the real font so shaping widths are right."""
    words = []
    for w in text.split():
        # a Quranic pause mark (e.g. ۚ) is its own space-separated token; alone at the start
        # of a row it has no letter to sit on and draws over a dotted circle, so keep it with
        # the word before it
        if words and all(unicodedata.category(c) == "Mn" for c in w):
            words[-1] += " " + w
        else:
            words.append(w)
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt, direction="rtl", language="ar") <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def balanced(wrap, width, step, floor):
    """Rows from wrap(width), re-wrapped narrower when the last row is a single word.

    Narrows by step until the last row has two words, keeping the same number of rows;
    if that is impossible the original rows are kept, so a slide never grows taller.
    """
    rows = wrap(width)
    w = width - step
    while len(rows) > 1 and len(rows[-1].split()) == 1 and w >= floor:
        cand = wrap(w)
        if len(cand) != len(rows):
            break
        if len(cand[-1].split()) > 1:
            return cand
        w -= step
    return rows


def draw_ar(draw, text, y, size, fill, max_w=W - 320, line_gap=1.55, balance=False):
    fnt = font(AR_FONT, size)
    rows = (balanced(lambda w: wrap_arabic(draw, text, fnt, w), max_w, 20, max_w // 2) if balance
            else wrap_arabic(draw, text, fnt, max_w))
    for line in rows:
        w = draw.textlength(line, font=fnt, direction="rtl", language="ar")
        draw.text(((W - w) / 2, y), line, font=fnt, fill=fill, direction="rtl", language="ar")
        y += int(size * line_gap)
    return y


def wrap_en(text, width):
    """English rows; never break inside a hyphenated word ("al-" then "Hasan" on the next row)."""
    return textwrap.wrap(text, width=width, break_on_hyphens=False)


def draw_en(draw, text, y, size, fill, chars=64, line_gap=1.4, balance=False):
    fnt = font(EN_FONT, size)
    rows = (balanced(lambda c: wrap_en(text, c), chars, 1, chars // 2) if balance
            else wrap_en(text, chars))
    for line in rows:
        w = draw.textlength(line, font=fnt)
        draw.text(((W - w) / 2, y), line, font=fnt, fill=fill)
        y += int(size * line_gap)
    return y


def new_frame():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([40, 40, W - 40, H - 40], outline=GOLD, width=3)
    return img, d


def slide_title(ep):
    img, d = new_frame()
    y = draw_ar(d, f"سورة {ep['surah_name_ar']}", 250, 100, GOLD)
    y = draw_en(d, f"Surah {ep['surah_name_en']}", y + 20, 54, WHITE)
    y = draw_en(d, f"Ayah {ep['ayahs']}", y + 10, 46, MUTED)
    y = draw_ar(d, "تفسير موثّق", y + 70, 64, WHITE)
    draw_en(d, "Sourced tafsir", y + 10, 42, MUTED)
    return img


AYAH_TOP, AYAH_BOTTOM = 120, H - 200  # the block of the ayah slide between the frame and the surah label


def ayah_translation(ep):
    """The translation as drawn: the Latin fonts have no glyph for ﷺ, which drew as an empty box."""
    tr = ep.get("translation_en")
    return tr.replace("ﷺ", "peace be upon him") if tr else tr


def ayah_layout(d, ep):
    """Largest sizes at which verse plus translation fit the ayah slide.

    Returns (size, tr_size, tr_chars, height, fits). When even the smallest sizes do not
    fit, fits is False and the episode is rendered on two ayah slides instead.
    """
    tr = ayah_translation(ep)
    for size in range(96, 39, -4):
        tr_size = max(28, min(44, int(size * 0.46)))
        tr_chars = int(1560 / (tr_size * 0.5))  # characters per line at this size, about 64 at 44 px
        h = len(wrap_arabic(d, ep["ayah_text_ar"], font(AR_FONT, size), W - 320)) * int(size * 1.6)
        if tr:
            h += 40 + len(wrap_en(tr, tr_chars)) * int(tr_size * 1.4) + 16 + int(30 * 1.4)
        if h <= AYAH_BOTTOM - AYAH_TOP:
            return size, tr_size, tr_chars, h, True
    return size, tr_size, tr_chars, h, False


def slide_ayah(ep):
    """Ayah text plus translation, shrunk to the largest size that fits and vertically centred.

    Returns a list of frames: one, or two (the verse, then its translation) for a verse so
    long that both cannot share a frame even at 40 px Arabic and 28 px translation.
    """
    img, d = new_frame()
    tr = ayah_translation(ep)
    label = f"{ep['surah_name_en']} {ep['ayahs']}"
    ed = ", ".join(dict.fromkeys(v for v in (ep.get("translation_edition"), ep.get("translation_translator")) if v))
    size, tr_size, tr_chars, h, fits = ayah_layout(d, ep)
    if fits or not tr:
        y = AYAH_TOP + max(0, (AYAH_BOTTOM - AYAH_TOP - h) // 2)
        y = draw_ar(d, ep["ayah_text_ar"], y, size, GOLD, line_gap=1.6)
        if tr:
            y = draw_en(d, tr, y + 40, tr_size, WHITE, chars=tr_chars)
            draw_en(d, ed, y + 16, 30, MUTED)
        draw_en(d, label, H - 150, 38, MUTED)
        return [img]
    # Too long for one frame (2:282 is the first): the verse alone, then the translation alone.
    for size in range(96, 39, -4):
        h = len(wrap_arabic(d, ep["ayah_text_ar"], font(AR_FONT, size), W - 320)) * int(size * 1.6)
        if h <= AYAH_BOTTOM - AYAH_TOP:
            break
    y = AYAH_TOP + max(0, (AYAH_BOTTOM - AYAH_TOP - h) // 2)
    draw_ar(d, ep["ayah_text_ar"], y, size, GOLD, line_gap=1.6)
    draw_en(d, label, H - 150, 38, MUTED)
    img2, d2 = new_frame()
    for tr_size in range(44, 27, -2):
        tr_chars = int(1560 / (tr_size * 0.5))
        h = len(wrap_en(tr, tr_chars)) * int(tr_size * 1.4) + 16 + int(30 * 1.4)
        if h <= AYAH_BOTTOM - AYAH_TOP:
            break
    y = AYAH_TOP + max(0, (AYAH_BOTTOM - AYAH_TOP - h) // 2)
    y = draw_en(d2, tr, y, tr_size, WHITE, chars=tr_chars)
    draw_en(d2, ed, y + 16, 30, MUTED)
    draw_en(d2, label, H - 150, 38, MUTED)
    return [img, img2]


def slide_line(ep, line, idx, total, src_names):
    img, d = new_frame()
    # balance: no summary slide ends on a one-word row (1,758 did before 2026-12-11)
    y = draw_ar(d, line["ar"], 170, 62, WHITE, balance=True)
    d.line([(400, y + 30), (W - 400, y + 30)], fill=GOLD, width=2)
    y = draw_en(d, line["en"], y + 80, 42, WHITE, balance=True)
    names = " + ".join(src_names[s] for s in line["source_ids"])
    draw_en(d, f"Source: {names}", H - 190, 32, GOLD, chars=90)
    draw_en(d, f"{idx} / {total}", H - 120, 30, MUTED)
    return img


def slide_sources(ep):
    img, d = new_frame()
    y = draw_ar(d, "المصادر", 110, 72, GOLD)
    for s in ep["sources"]:
        y = draw_ar(d, s["name_ar"], y + 20, 50, WHITE)
        y = draw_en(d, f"{s['name_en']} ({s['author']})", y, 34, MUTED)
    y += 40
    y = draw_en(d, CREDIT_EN, y, 36, GOLD)
    y = draw_ar(d, CREDIT_AR, y + 6, 42, GOLD)
    draw_en(d, RECITATION_CREDIT_EN, y + 14, 32, MUTED)
    draw_en(d, "Condensed summary. Read the full tafsir at the links in the description.",
            H - 130, 30, MUTED)
    return img


def duration_for(*texts):
    chars = sum(len(t) for t in texts)
    return max(4.0, min(14.0, chars / 14.0))


def ayah_keys(ayahs):
    """'1:1' -> [(1, 1)]; '2:255-257' -> [(2, 255), (2, 256), (2, 257)]."""
    surah, rng = ayahs.split(":")
    first, _, last = rng.partition("-")
    return [(int(surah), a) for a in range(int(first), int(last or first) + 1)]


def download(url, path):
    """One file, with a timeout and three tries (as in render_surahs.py): a stalled connection
    must not hold the queue until the six-hour job limit."""
    for attempt in range(1, DOWNLOAD_ATTEMPTS + 1):
        try:
            with urllib.request.urlopen(url, timeout=60) as r, open(path, "wb") as f:
                f.write(r.read())
            if os.path.getsize(path) > 0:
                return
            err = "empty file"
        except (urllib.error.URLError, OSError, http.client.HTTPException) as e:
            err = e
        if attempt < DOWNLOAD_ATTEMPTS:
            time.sleep(5 * attempt)
    raise SystemExit(f"Could not download recitation {url} after {DOWNLOAD_ATTEMPTS} tries: {err}")


def fetch_recitation(ayahs, dest_dir):
    """Download the per-ayah MP3s from EveryAyah.com, join them, return (path, seconds)."""
    parts = []
    for surah, ayah in ayah_keys(ayahs):
        url = f"https://everyayah.com/data/{RECITER_ID}/{surah:03d}{ayah:03d}.mp3"
        path = os.path.join(dest_dir, f"{surah:03d}{ayah:03d}.mp3")
        download(url, path)
        parts.append(path)
    audio = parts[0]
    if len(parts) > 1:
        list_path = os.path.join(dest_dir, "audio_list.txt")
        with open(list_path, "w") as f:
            f.write("\n".join(f"file '{os.path.abspath(p)}'" for p in parts))
        audio = os.path.join(dest_dir, "recitation.mp3")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                        "-i", list_path, "-c", "copy", audio], check=True)
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                            "-of", "csv=p=0", audio], check=True, capture_output=True, text=True)
    return audio, float(probe.stdout.strip())


TH_W, TH_H = 1280, 720  # YouTube thumbnail size


def draw_lamp(d, cx, top, h, color):
    """A small hanging lamp in strokes, the channel mark: chain, cap, body, flame, finial."""
    k = h / 360.0
    w = int(max(3, 7 * k * 1.6))
    d.line([(cx, top), (cx, top + 78 * k)], fill=color, width=w)
    d.ellipse([cx - 9 * k, top + 77 * k, cx + 9 * k, top + 95 * k], fill=color)
    d.polygon([(cx - 40 * k, top + 104 * k), (cx + 40 * k, top + 104 * k),
               (cx + 28 * k, top + 134 * k), (cx - 28 * k, top + 134 * k)], outline=color, width=w)
    d.ellipse([cx - 60 * k, top + 134 * k, cx + 60 * k, top + 316 * k], outline=color, width=w)
    d.ellipse([cx - 14 * k, top + 196 * k, cx + 14 * k, top + 256 * k], fill=(255, 226, 163))
    d.ellipse([cx - 10 * k, top + 318 * k, cx + 10 * k, top + 338 * k], fill=color)
    d.line([(cx, top + 338 * k), (cx, top + 356 * k)], fill=color, width=w)


def thumbnail(ep):
    """1280 x 720 thumbnail: the episode's Arabic hook large and right-aligned, the surah and
    ayah under it, the lamp mark on the right. Sized to stay readable at 320 px wide."""
    img = Image.new("RGB", (TH_W, TH_H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([24, 24, TH_W - 24, TH_H - 24], outline=GOLD, width=4)
    draw_lamp(d, TH_W - 130, 48, 250, GOLD)
    right = TH_W - 250
    max_w = right - 90
    hook = ep["title_ar"].split(" | ")[0]  # the Arabic hook without the "| تفسير ... (n)" suffix
    n = ep["ayahs"].split(":")[-1]
    label_ar = f"سورة {ep['surah_name_ar']}، الآية {n}"
    label_top = TH_H - 230 + d.textbbox((0, 0), label_ar, font=font(AR_FONT, 56), direction="rtl", language="ar")[1]
    for size in range(100, 55, -4):
        fnt = font(AR_FONT, size)
        lines = balanced(lambda w: wrap_arabic(d, hook, fnt, w), max_w, 20, max_w // 2)
        # at most 3 rows, and the last row's glyphs clear the gold surah label under them
        # (3 rows at 100 px reached into the label on 254 episodes)
        bottom = 96 + (len(lines) - 1) * int(size * 1.5) + d.textbbox(
            (0, 0), lines[-1], font=fnt, direction="rtl", language="ar")[3]
        if len(lines) <= 3 and bottom <= label_top - 16:
            break
    y = 96
    for line in lines:
        w = d.textlength(line, font=fnt, direction="rtl", language="ar")
        d.text((right - w, y), line, font=fnt, fill=WHITE, direction="rtl", language="ar")
        y += int(size * 1.5)
    fnt = font(AR_FONT, 56)
    w = d.textlength(label_ar, font=fnt, direction="rtl", language="ar")
    d.text((right - w, TH_H - 230), label_ar, font=fnt, fill=GOLD, direction="rtl", language="ar")
    fnt = font(EN_FONT, 40)
    label = f"{ep['surah_name_en']} {ep['ayahs']}"
    d.text((right - d.textlength(label, font=fnt), TH_H - 140), label, font=fnt, fill=MUTED)
    fnt = font(EN_FONT, 30)
    d.text((90, TH_H - 90), "The Light |", font=fnt, fill=MUTED)
    x = 90 + d.textlength("The Light | ", font=fnt)
    d.text((x, TH_H - 96), "المصباح", font=font(AR_FONT, 32), fill=MUTED, direction="rtl", language="ar")
    return img


def srt_time(sec):
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def write_srt(path, cues):
    """cues: (start, end, text); empty texts are skipped. Returns the number written."""
    out, n = [], 0
    for start, end, text in cues:
        text = (text or "").strip()
        if not text:
            continue
        n += 1
        out.append(f"{n}\n{srt_time(start)} --> {srt_time(end)}\n{text}\n")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    return n



def episode_tags(ep):
    """Search tags for one episode, in both languages; the uploader merges them with YOUTUBE_TAGS."""
    en, ar, ref = ep["surah_name_en"], ep["surah_name_ar"], ep["ayahs"]
    tags = ["Quran", "Tafsir", "القرآن", "تفسير", "Islam", f"Surah {en}", en, f"سورة {ar}", ar,
            f"{en} {ref}", f"Quran {ref}", "Tafsir al-Sa'di", "تفسير السعدي", "Tafsir Ibn Kathir",
            "تفسير ابن كثير", "Quran in English", "Quran explained"]
    return list(dict.fromkeys(t for t in tags if t))


def episode_title(ep):
    """The YouTube title, whole and at most 100 characters (the uploader would cut it mid-word):
    the first of these that fits. Every one keeps the surah and ayah."""
    hook_ar, hook_en = ep["title_ar"].split(" | ")[0], ep["title_en"].split(" | ")[0]
    for t in (f"{ep['title_ar']} | {ep['title_en']}",
              f"{ep['title_ar']} | {hook_en}",
              f"{hook_ar} | {hook_en} | {ep['surah_name_en']} {ep['ayahs']}",
              f"{hook_ar} | {hook_en} | {ep['ayahs']}",
              ep["title_ar"]):
        if len(t) <= 100:
            return t
    raise SystemExit(f"Title is {len(t)} characters, over YouTube's 100: {t}")


def build_metadata(ep):
    src_lines = [f"- {s['name_en']} ({s['author']}): {s['url']}" for s in ep["sources"]]
    body = [
        episode_title(ep),
        "",
        ep["ayah_text_ar"],
        f"{ep['surah_name_en']} {ep['ayahs']}",
        "",
    ]
    for line in ep["summary"]:
        body.append(line["ar"])
        body.append(line["en"])
        body.append("")
    body.append("Sources:")
    body.extend(src_lines)
    body.append("")
    body.append(CREDIT_EN)
    body.append(RECITATION_CREDIT_EN)
    body.append(ep.get("translation_note", ""))
    body.append("This is a condensed summary of the cited tafsirs, not a fatwa. Please read the full sources.")
    body.append("")
    body.append("#Quran #Tafsir #" + "".join(c for c in ep["surah_name_en"] if c.isalnum()))

    def size(lines):  # the first line is the title; the description is the rest
        return len("\n".join(lines[1:]).encode("utf-8"))

    if size(body) > MAX_DESCRIPTION_BYTES:
        # A long ayah (2:282 and others): leave its text out of the description, since the video
        # shows it and the reference line stays, so nothing at the end is cut
        body.remove(ep["ayah_text_ar"])
    if size(body) > MAX_DESCRIPTION_BYTES:
        raise SystemExit(f"Description is {size(body)} bytes, over {MAX_DESCRIPTION_BYTES}")
    return "\n".join(body)


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    ep_path, out_dir = sys.argv[1], sys.argv[2]
    if not features.check("raqm"):
        raise SystemExit("Pillow was built without libraqm: install libraqm0 for Arabic shaping")
    with open(ep_path, encoding="utf-8") as f:
        ep = json.load(f)
    os.makedirs(out_dir, exist_ok=True)
    name = f"{ep['id']:03d}"
    frames_dir = os.path.join(out_dir, f"frames_{name}")
    os.makedirs(frames_dir, exist_ok=True)

    src_names = {s["id"]: s["name_en"] for s in ep["sources"]}
    audio, audio_sec = fetch_recitation(ep["ayahs"], frames_dir)
    ayah_frames = slide_ayah(ep)
    n = ep["ayahs"].split(":")[-1]
    # Each slide carries its caption text (Arabic, English) so the subtitle files share the
    # exact slide timings. Empty strings mean no cue for that slide.
    slides = [(slide_title(ep), TITLE_SEC,
               f"سورة {ep['surah_name_ar']}، الآية {n}", f"Surah {ep['surah_name_en']}, ayah {ep['ayahs']}"),
              (ayah_frames[0], round(audio_sec + 1.5, 2),
               ep["ayah_text_ar"], "" if len(ayah_frames) > 1 else ep.get("translation_en", ""))]
    if len(ayah_frames) > 1:  # a verse too long for one frame: its translation gets a slide of its own
        slides.append((ayah_frames[1], duration_for(ep["translation_en"]), "", ep["translation_en"]))
    total = len(ep["summary"])
    for i, line in enumerate(ep["summary"], start=1):
        slides.append((slide_line(ep, line, i, total, src_names), duration_for(line["ar"], line["en"]),
                       line["ar"], line["en"]))
    src_ar = "المصادر: " + "، ".join(s_["name_ar"] for s_ in ep["sources"])
    src_en = "Sources: " + ", ".join(src_names[s_["id"]] for s_ in ep["sources"])
    slides.append((slide_sources(ep), 7.0, src_ar, src_en))
    cues_ar, cues_en, t = [], [], 0.0
    for _, dur, ar, en in slides:
        cues_ar.append((t, t + dur, ar))
        cues_en.append((t, t + dur, en))
        t += dur
    slides = [(img, dur) for img, dur, _, _ in slides]

    concat = []
    for i, (img, dur) in enumerate(slides):
        p = os.path.join(frames_dir, f"s{i:02d}.png")
        img.save(p)
        concat.append(f"file '{os.path.abspath(p)}'\nduration {dur}")
    concat.append(f"file '{os.path.abspath(os.path.join(frames_dir, f's{len(slides) - 1:02d}.png'))}'")
    list_path = os.path.join(frames_dir, "list.txt")
    with open(list_path, "w") as f:
        f.write("\n".join(concat))

    mp4 = os.path.join(out_dir, f"episode_{name}.mp4")
    total_sec = sum(d for _, d in slides)
    # Recitation starts when the ayah slide appears, then repeats (1 s pause between repeats)
    # until the video ends, with a short fade so the last repeat does not cut off abruptly.
    audio_filter = (
        f"[1:a]apad=pad_dur=1,aloop=loop=-1:size=2147483647,adelay=delays={int(TITLE_SEC * 1000)}:all=1,"
        f"atrim=end={total_sec},afade=t=out:st={total_sec - 1.5}:d=1.5[a]"
    )
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", list_path,
        "-i", audio, "-filter_complex", audio_filter, "-map", "0:v", "-map", "[a]",
        "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart", mp4,
    ], check=True)

    meta = os.path.join(out_dir, f"episode_{name}_metadata.txt")
    with open(meta, "w", encoding="utf-8") as f:
        f.write(build_metadata(ep))
    # Sidecars next to the video, picked up by upload_youtube.py by name: the thumbnail and
    # one subtitle file per language, timed to the slides.
    thumb = os.path.join(out_dir, f"episode_{name}_thumb.jpg")
    thumbnail(ep).save(thumb, "JPEG", quality=90)
    with open(os.path.join(out_dir, f"episode_{name}_tags.txt"), "w", encoding="utf-8") as f:
        f.write(", ".join(episode_tags(ep)))
    n_ar = write_srt(os.path.join(out_dir, f"episode_{name}.ar.srt"), cues_ar)
    n_en = write_srt(os.path.join(out_dir, f"episode_{name}.en.srt"), cues_en)
    print(f"Wrote {mp4} ({total_sec:.0f}s), {meta}, {thumb}, captions ar {n_ar} cues, en {n_en} cues")
    return 0


if __name__ == "__main__":
    sys.exit(main())
