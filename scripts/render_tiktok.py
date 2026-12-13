#!/usr/bin/env python3
"""Render one tafseer episode as a vertical TikTok video (1080x1920), with its cover and caption.

The YouTube video (render.py) is untouched; this reuses its fonts, wrapping, colours and
recitation download, and changes what TikTok needs:
  - vertical 9:16, every slide's text inside TikTok's safe zone (clear of the buttons on the
    right and the caption at the bottom), shrunk to fit instead of overflowing;
  - no silent title slide: the video opens on the ayah with the recitation from the first
    second, and the surah and ayah sit in a header on every slide;
  - quicker pacing (each summary line 3.5 to 11 s, sources 5 s); every line is kept, since
    dropping one could drop a condition or a hedge the sources give.

Writes, in OUT_DIR: episode_NNN_tiktok.mp4, episode_NNN_tiktok_thumb.jpg (the cover, picked up
by upload_tiktok.py by name) and episode_NNN_tiktok.txt (the caption: first line the hook, the
rest the description, the format upload_tiktok.py reads).

Usage:
  python scripts/render_tiktok.py episodes/001.json out/
  python scripts/render_tiktok.py --check episodes/*.json   # lay out every slide, render nothing;
                                                            # exits 1 if any text does not fit
"""
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, features

import render
from render import (AR_FONT, BG, EN_FONT, GOLD, MUTED, WHITE, CREDIT_AR, CREDIT_EN, RECITATION_CREDIT_EN,
                    ayah_translation, balanced, draw_lamp, fetch_recitation, font, wrap_arabic, wrap_en)

W, H = 1080, 1920
# TikTok draws its buttons down the right edge and the caption over the bottom fifth, so text
# stays in a centred column and above BODY_BOTTOM; the source and counter sit just under it.
TEXT_W = 820
BODY_TOP, BODY_BOTTOM = 400, 1380
SOURCE_Y, COUNTER_Y = 1410, 1475
SOURCES_SEC = 5.0
CHANNEL_URL = "https://www.youtube.com/@TheLightMisbah"
CAPTION_MAX = 2200


class DoesNotFit(Exception):
    pass


def ar_rows(d, text, size, balance=False):
    fnt = font(AR_FONT, size)
    if balance:
        return balanced(lambda w: wrap_arabic(d, text, fnt, w), TEXT_W, 20, TEXT_W // 2)
    return wrap_arabic(d, text, fnt, TEXT_W)


def en_chars(size):
    """Characters per row of TEXT_W at this size (Noto Sans averages about half the size)."""
    return int(TEXT_W / (size * 0.5))


def en_rows(text, size, balance=False):
    c = en_chars(size)
    return balanced(lambda n: wrap_en(text, n), c, 1, c // 2) if balance else wrap_en(text, c)


def draw_rows(d, rows, y, size, fill, ar, gap):
    fnt = font(AR_FONT if ar else EN_FONT, size)
    for line in rows:
        kw = {"direction": "rtl", "language": "ar"} if ar else {}
        w = d.textlength(line, font=fnt, **kw)
        d.text(((W - w) / 2, y), line, font=fnt, fill=fill, **kw)
        y += int(size * gap)
    return y


def new_frame(ep):
    """Background, gold frame and the header every slide carries: lamp, surah and ayah."""
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([32, 32, W - 32, H - 32], outline=GOLD, width=3)
    draw_lamp(d, W // 2, 90, 120, GOLD)
    n = ep["ayahs"].split(":")[-1]
    draw_rows(d, [f"سورة {ep['surah_name_ar']}، الآية {n}"], 225, 46, GOLD, True, 1.5)
    draw_rows(d, [f"{ep['surah_name_en']} {ep['ayahs']}"], 300, 32, MUTED, False, 1.4)
    return img, d


def fit_block(d, parts, sizes):
    """First size set whose stacked parts fit BODY_TOP..BODY_BOTTOM.

    parts: list of (text, ar, balance, gap, after); sizes: list of tuples, one size per part,
    largest first. Returns (sizes, rows per part, height). Raises DoesNotFit."""
    for sz in sizes:
        rows, h = [], 0
        for (text, ar, bal, gap, after), s in zip(parts, sz):
            r = ar_rows(d, text, s, bal) if ar else en_rows(text, s, bal)
            rows.append(r)
            h += len(r) * int(s * gap) + after
        if h <= BODY_BOTTOM - BODY_TOP:
            return sz, rows, h
    raise DoesNotFit


def draw_block(d, parts, sz, rows, h, fills):
    y = BODY_TOP + (BODY_BOTTOM - BODY_TOP - h) // 2
    for (text, ar, bal, gap, after), s, r, fill in zip(parts, sz, rows, fills):
        y = draw_rows(d, r, y, s, fill, ar, gap) + after
    return y


def slides_ayah(ep, d=None):
    """The verse and its translation on one slide, or on two when they cannot share one."""
    tr = ayah_translation(ep)
    ed = ", ".join(dict.fromkeys(v for v in (ep.get("translation_edition"), ep.get("translation_translator")) if v))
    probe = d or ImageDraw.Draw(Image.new("RGB", (W, H)))
    verse = (ep["ayah_text_ar"], True, False, 1.6, 0)
    if tr:
        parts = [(ep["ayah_text_ar"], True, False, 1.6, 40), (tr, False, False, 1.4, 16), (ed, False, False, 1.4, 0)]
        sizes = [(a, max(28, min(40, int(a * 0.46))), 26) for a in range(84, 35, -4)]
        try:
            fit = fit_block(probe, parts, sizes)
            return [(parts, fit, (GOLD, WHITE, MUTED))]
        except DoesNotFit:
            pass
        alone = fit_block(probe, [verse], [(a,) for a in range(84, 35, -4)])
        tr_parts = [(tr, False, False, 1.4, 16), (ed, False, False, 1.4, 0)]
        tr_fit = fit_block(probe, tr_parts, [(s, 26) for s in range(40, 23, -2)])
        return [([verse], alone, (GOLD,)), (tr_parts, tr_fit, (WHITE, MUTED))]
    return [([verse], fit_block(probe, [verse], [(a,) for a in range(84, 35, -4)]), (GOLD,))]


def slide_line_layout(d, line):
    parts = [(line["ar"], True, True, 1.55, 70), (line["en"], False, True, 1.4, 0)]
    return parts, fit_block(d, parts, [(a, e) for a, e in zip(range(60, 35, -2), range(42, 25, -1))])


def draw_line(ep, line, idx, total, src_names):
    img, d = new_frame(ep)
    parts, (sz, rows, h) = slide_line_layout(d, line)
    y = BODY_TOP + (BODY_BOTTOM - BODY_TOP - h) // 2
    y = draw_rows(d, rows[0], y, sz[0], WHITE, True, 1.55)
    d.line([(W // 2 - 180, y + 25), (W // 2 + 180, y + 25)], fill=GOLD, width=2)
    draw_rows(d, rows[1], y + 70, sz[1], WHITE, False, 1.4)
    names = " + ".join(src_names[s] for s in line["source_ids"])
    draw_rows(d, wrap_en(f"Source: {names}", en_chars(28)), SOURCE_Y, 28, GOLD, False, 1.3)
    draw_rows(d, [f"{idx} / {total}"], COUNTER_Y + 20, 28, MUTED, False, 1.3)
    return img


def sources_parts(ep):
    parts = [("المصادر", True, False, 1.5, 20)]
    for s in ep["sources"]:
        parts.append((s["name_ar"], True, False, 1.5, 0))
        parts.append((f"{s['name_en']} ({s['author']})", False, False, 1.4, 20))
    parts += [(CREDIT_EN, False, False, 1.4, 6), (CREDIT_AR, True, False, 1.5, 6),
              (RECITATION_CREDIT_EN, False, False, 1.4, 20),
              ("Condensed summary. Full tafsir links on YouTube: @TheLightMisbah", False, False, 1.4, 0)]
    return parts


def sources_sizes(parts):
    """Per-part sizes for the sources slide at scale k, largest first."""
    out = []
    for k in [x / 100 for x in range(100, 59, -5)]:
        sz = []
        for i, (text, ar, *_rest) in enumerate(parts):
            if i == 0:
                sz.append(int(64 * k))
            elif ar:
                sz.append(int(44 * k))
            else:
                sz.append(int(30 * k))
        out.append(tuple(sz))
    return out


def draw_sources(ep):
    img, d = new_frame(ep)
    parts = sources_parts(ep)
    sz, rows, h = fit_block(d, parts, sources_sizes(parts))
    fills = [GOLD] + [WHITE if ar else MUTED for _, ar, *_ in parts[1:-4]] + [GOLD, GOLD, MUTED, MUTED]
    draw_block(d, parts, sz, rows, h, fills)
    return img


def duration_for(*texts):
    chars = sum(len(t) for t in texts)
    return max(3.5, min(11.0, chars / 16.0))


def cover(ep):
    """1080 x 1920 cover: lamp, the Arabic hook large, the surah and ayah, the channel name."""
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([32, 32, W - 32, H - 32], outline=GOLD, width=4)
    draw_lamp(d, W // 2, 260, 300, GOLD)
    hook = ep["title_ar"].split(" | ")[0]
    hook_en = ep["title_en"].split(" | ")[0]
    n = ep["ayahs"].split(":")[-1]
    for a in range(110, 51, -4):
        rows_ar = ar_rows(d, hook, a, True)
        rows_en = en_rows(hook_en, max(34, a // 2), True)
        h = len(rows_ar) * int(a * 1.45) + 30 + len(rows_en) * int(max(34, a // 2) * 1.35)
        if len(rows_ar) <= 4 and h <= 700:
            break
    y = 640 + (700 - h) // 2
    y = draw_rows(d, rows_ar, y, a, WHITE, True, 1.45) + 30
    draw_rows(d, rows_en, y, max(34, a // 2), MUTED, False, 1.35)
    draw_rows(d, [f"سورة {ep['surah_name_ar']}، الآية {n}"], 1400, 56, GOLD, True, 1.5)
    draw_rows(d, [f"{ep['surah_name_en']} {ep['ayahs']}"], 1490, 38, MUTED, False, 1.4)
    return img


def caption(ep):
    """First line the hook (TikTok shows only the start), then the reference and hashtags,
    then the sources; cut to TikTok's 2,200 characters at a line."""
    hook_ar, hook_en = ep["title_ar"].split(" | ")[0], ep["title_en"].split(" | ")[0]
    n = ep["ayahs"].split(":")[-1]
    surah_tag = "".join(c for c in ep["surah_name_en"] if c.isalnum())
    lines = [
        f"{hook_ar} | {hook_en}",
        "",
        f"سورة {ep['surah_name_ar']}، الآية {n} | {ep['surah_name_en']} {ep['ayahs']}",
        "",
        f"#Quran #Tafsir #القرآن #تفسير #Islam #Surah{surah_tag} #QuranExplained",
        "",
        "Sources / المصادر:",
    ]
    lines += [f"- {s['name_en']} ({s['author']})" for s in ep["sources"]]
    lines += ["", "Condensed summary, not a fatwa. Full tafsir and links on YouTube:", CHANNEL_URL]
    return "\n".join(lines)[:CAPTION_MAX]


def layout_all(ep):
    """Every slide's layout, as rendering would do it; raises DoesNotFit."""
    d = ImageDraw.Draw(Image.new("RGB", (W, H)))
    slides_ayah(ep, d)
    for line in ep["summary"]:
        slide_line_layout(d, line)
    parts = sources_parts(ep)
    fit_block(d, parts, sources_sizes(parts))


def check(paths):
    bad, split = [], []
    for p in paths:
        with open(p, encoding="utf-8") as f:
            ep = json.load(f)
        try:
            layout_all(ep)
            if len(slides_ayah(ep)) > 1:
                split.append(ep["id"])
        except DoesNotFit:
            bad.append(ep["id"])
    print(f"checked {len(paths)} episodes; ayah slides split in two: {len(split)}; "
          f"do not fit: {bad if bad else 'none'}")
    return 1 if bad else 0


def main():
    if len(sys.argv) >= 2 and sys.argv[1] == "--check":
        return check(sys.argv[2:])
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    ep_path, out_dir = sys.argv[1], sys.argv[2]
    if not features.check("raqm"):
        raise SystemExit("Pillow was built without libraqm: install libraqm0 for Arabic shaping")
    with open(ep_path, encoding="utf-8") as f:
        ep = json.load(f)
    name = f"{ep['id']:03d}"
    frames_dir = os.path.join(out_dir, f"tiktok_frames_{name}")
    os.makedirs(frames_dir, exist_ok=True)

    src_names = {s["id"]: s["name_en"] for s in ep["sources"]}
    audio, audio_sec = fetch_recitation(ep["ayahs"], frames_dir)
    slides = []
    for i, (parts, (sz, rows, h), fills) in enumerate(slides_ayah(ep)):
        img, d = new_frame(ep)
        draw_block(d, parts, sz, rows, h, fills)
        # the verse slide holds for one recitation; a separate translation slide by its length
        dur = round(audio_sec + 1.0, 2) if i == 0 else duration_for(ayah_translation(ep))
        slides.append((img, dur))
    total = len(ep["summary"])
    for i, line in enumerate(ep["summary"], start=1):
        slides.append((draw_line(ep, line, i, total, src_names), duration_for(line["ar"], line["en"])))
    slides.append((draw_sources(ep), SOURCES_SEC))

    concat = []
    for i, (img, dur) in enumerate(slides):
        p = os.path.join(frames_dir, f"s{i:02d}.png")
        img.save(p)
        concat.append(f"file '{os.path.abspath(p)}'\nduration {dur}")
    concat.append(f"file '{os.path.abspath(os.path.join(frames_dir, f's{len(slides) - 1:02d}.png'))}'")
    list_path = os.path.join(frames_dir, "list.txt")
    with open(list_path, "w") as f:
        f.write("\n".join(concat))

    mp4 = os.path.join(out_dir, f"episode_{name}_tiktok.mp4")
    total_sec = sum(dur for _, dur in slides)
    # The recitation starts with the video and repeats (1 s pause) to the end, fading out
    audio_filter = (f"[1:a]apad=pad_dur=1,aloop=loop=-1:size=2147483647,"
                    f"atrim=end={total_sec},afade=t=out:st={total_sec - 1.5}:d=1.5[a]")
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", list_path,
        "-i", audio, "-filter_complex", audio_filter, "-map", "0:v", "-map", "[a]",
        "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart", mp4,
    ], check=True)
    cover(ep).save(os.path.join(out_dir, f"episode_{name}_tiktok_thumb.jpg"), "JPEG", quality=90)
    with open(os.path.join(out_dir, f"episode_{name}_tiktok.txt"), "w", encoding="utf-8") as f:
        f.write(caption(ep))
    print(f"Wrote {mp4} ({total_sec:.0f}s, {len(slides)} slides), cover and caption")
    return 0


if __name__ == "__main__":
    sys.exit(main())
