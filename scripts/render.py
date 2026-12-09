#!/usr/bin/env python3
"""Render one episode to a silent vertical MP4 (1080x1920) and a metadata text file.

Needs: Pillow with libraqm (for Arabic shaping), ffmpeg, and a Noto Naskh Arabic font.
No audio, no recitation. Text only.

Usage: python scripts/render.py episodes/001.json out/
"""
import json
import os
import subprocess
import sys
import textwrap

from PIL import Image, ImageDraw, ImageFont, features

W, H = 1080, 1920
BG = (14, 38, 33)
GOLD = (222, 190, 120)
WHITE = (245, 242, 232)
MUTED = (170, 190, 182)

CREDIT_EN = "Quran data provided by Quran Foundation."
CREDIT_AR = "بيانات القرآن مقدمة من مؤسسة القرآن."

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
    words = text.split()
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


def draw_ar(draw, text, y, size, fill, max_w=W - 160, line_gap=1.55):
    fnt = font(AR_FONT, size)
    for line in wrap_arabic(draw, text, fnt, max_w):
        w = draw.textlength(line, font=fnt, direction="rtl", language="ar")
        draw.text(((W - w) / 2, y), line, font=fnt, fill=fill, direction="rtl", language="ar")
        y += int(size * line_gap)
    return y


def draw_en(draw, text, y, size, fill, chars=34, line_gap=1.4):
    fnt = font(EN_FONT, size)
    for line in textwrap.wrap(text, width=chars):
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
    y = draw_ar(d, f"سورة {ep['surah_name_ar']}", 520, 90, GOLD)
    y = draw_en(d, f"Surah {ep['surah_name_en']}", y + 20, 54, WHITE)
    y = draw_en(d, f"Ayah {ep['ayahs']}", y + 20, 48, MUTED)
    draw_ar(d, "تفسير موثّق", y + 80, 64, WHITE)
    draw_en(d, "Sourced tafsir", y + 200, 44, MUTED)
    return img


def slide_ayah(ep):
    img, d = new_frame()
    y = draw_ar(d, ep["ayah_text_ar"], 560, 96, GOLD, line_gap=1.7)
    if ep.get("translation_en"):
        y = draw_en(d, ep["translation_en"], y + 60, 46, WHITE)
        ed = f"{ep.get('translation_edition', '')}, {ep.get('translation_translator', '')}"
        draw_en(d, ed, y + 30, 32, MUTED)
    draw_en(d, f"{ep['surah_name_en']} {ep['ayahs']}", H - 260, 38, MUTED)
    return img


def slide_line(ep, line, idx, total, src_names):
    img, d = new_frame()
    y = draw_ar(d, line["ar"], 330, 66, WHITE)
    d.line([(200, y + 40), (W - 200, y + 40)], fill=GOLD, width=2)
    y = draw_en(d, line["en"], y + 100, 46, WHITE)
    names = " + ".join(src_names[s] for s in line["source_ids"])
    draw_en(d, f"Source: {names}", H - 400, 34, GOLD, chars=40)
    draw_en(d, f"{idx} / {total}", H - 200, 32, MUTED)
    return img


def slide_sources(ep):
    img, d = new_frame()
    y = draw_ar(d, "المصادر", 300, 80, GOLD)
    for s in ep["sources"]:
        y = draw_ar(d, s["name_ar"], y + 30, 56, WHITE)
        y = draw_en(d, f"{s['name_en']} ({s['author']})", y, 36, MUTED, chars=40)
    y += 60
    y = draw_en(d, CREDIT_EN, y, 38, GOLD, chars=40)
    y = draw_ar(d, CREDIT_AR, y + 10, 44, GOLD)
    draw_en(d, "Condensed summary. Read the full tafsir at the links in the description.",
            H - 330, 32, MUTED, chars=44)
    return img


def duration_for(*texts):
    chars = sum(len(t) for t in texts)
    return max(4.0, min(14.0, chars / 14.0))


def build_metadata(ep):
    src_lines = [f"- {s['name_en']} ({s['author']}): {s['url']}" for s in ep["sources"]]
    body = [
        ep["title_ar"] + " | " + ep["title_en"] + " #Shorts",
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
    body.append(ep.get("translation_note", ""))
    body.append("This is a condensed summary of the cited tafsirs, not a fatwa. Please read the full sources.")
    body.append("")
    body.append("#Quran #Tafsir #AlFatihah #Shorts")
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
    slides = [(slide_title(ep), 3.0), (slide_ayah(ep), duration_for(ep["ayah_text_ar"]) + 2)]
    total = len(ep["summary"])
    for i, line in enumerate(ep["summary"], start=1):
        slides.append((slide_line(ep, line, i, total, src_names), duration_for(line["ar"], line["en"])))
    slides.append((slide_sources(ep), 7.0))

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
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", list_path,
        "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-movflags", "+faststart", mp4,
    ], check=True)

    meta = os.path.join(out_dir, f"episode_{name}_metadata.txt")
    with open(meta, "w", encoding="utf-8") as f:
        f.write(build_metadata(ep))
    total_sec = sum(d for _, d in slides)
    print(f"Wrote {mp4} ({total_sec:.0f}s) and {meta}")
    if total_sec > 180:
        print("WARNING: longer than 3 minutes, YouTube Shorts limit")
    return 0


if __name__ == "__main__":
    sys.exit(main())
