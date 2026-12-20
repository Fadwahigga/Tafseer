#!/usr/bin/env python3
"""Render one dua of the Duas playlist as a vertical TikTok video (1080x1920), with its cover and caption.

Duas 1 to 35 only: video 36 of the YouTube playlist (all the duas together) is too long for TikTok.
The YouTube video (render_duas.py) is untouched; this reuses render_tiktok.py's frame, safe zone and
fitting, render_duas.py's data, and render_surahs.py's per-ayah recitation, and changes what TikTok
needs:
  - no silent title slide: the video opens on the dua's ayah with the recitation from the first second;
  - the ayah slides recited REPEAT times, each lasting exactly its recitation (a split verse shares
    it), with the transliteration and the repeat counter under the text (fewer times when MAX_SECONDS
    is given, see below);
  - a short silent credits slide at the end.

Writes, in OUT_DIR: dua_NNN_tiktok.mp4, dua_NNN_tiktok_thumb.jpg (the cover, picked up by
upload_tiktok.py by name) and dua_NNN_tiktok.txt (the caption: first line the hook, the rest the
description, the format upload_tiktok.py reads).

Usage:
  python scripts/render_tiktok_duas.py N OUT_DIR   (N: 1 to 35)
  python scripts/render_tiktok_duas.py N OUT_DIR MAX_SECONDS
      # the YouTube Shorts (shorts_duas.yml): recited 3, 2 or 1 times, the most that keeps the
      # video at MAX_SECONDS or less (YouTube blocks a Short over 1 minute with a Content ID claim,
      # and Alafasy's recitation is claimed); exits 3 and writes nothing if once is already longer
  python scripts/render_tiktok_duas.py --check     # lay out every slide and cover of all 35,
                                                   # render nothing; exits 1 if any text does not fit
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, features

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_duas as D  # noqa: E402
import render_surahs as S  # noqa: E402
import render_tiktok as T  # noqa: E402
from render import CREDIT_AR, CREDIT_EN, GOLD, MUTED, WHITE, BG, draw_lamp  # noqa: E402

LAST = D.ALL_N - 1  # 35; video 36 is not posted
CREDITS_SEC = 4.0
REPEAT_WORDS = {D.REPEAT: (D.REPEAT_AR, D.REPEAT_EN), 2: ("مرتين", "twice")}  # 1: no repeat wording
TOO_LONG = 3  # exit code: over MAX_SECONDS even recited once


def ayah_ep(data, d, a):
    """The fields render_tiktok's frame and ayah layout read, for one ayah of a dua."""
    return dict(ayah_text_ar=a["text_ar"], translation_en=a["translation_en"], ayahs=a["key"],
                surah_name_ar=d["surah_name_ar"], surah_name_en=d["surah_name_en"],
                translation_edition=data["translation_edition"])


def translit_size(d, text):
    """Largest size from 34 down to 24 at which the transliteration fits one row."""
    for s in range(34, 23, -2):
        if len(T.en_rows(text, s)) == 1:
            return s
    raise T.DoesNotFit


def ayah_slides(data, d, a):
    """The ayah's slides as (image, share of its recitation), one or two (verse, then translation)."""
    ep = ayah_ep(data, d, a)
    probe = ImageDraw.Draw(Image.new("RGB", (T.W, T.H)))
    layouts = T.slides_ayah(ep, probe)
    size = translit_size(probe, d["translit"])
    out = []
    for parts, (sz, rows, h), fills in layouts:
        img, dr = T.new_frame(ep)
        T.draw_block(dr, parts, sz, rows, h, fills)
        T.draw_rows(dr, [d["translit"]], T.SOURCE_Y, size, GOLD, False, 1.3)
        out.append((img, dr))
    return [(img, dr, 1 / len(out)) for img, dr in out]


def credits_parts(data, rec):
    return [(f"بصوت القارئ {rec['name_ar']}", True, False, 1.5, 10),
            (f"Recitation: {rec['name_en']} (EveryAyah.com)", False, False, 1.4, 6),
            (f"Translation of the meanings: {data['translation_edition']}", False, False, 1.4, 30),
            (CREDIT_EN, False, False, 1.4, 6), (CREDIT_AR, True, False, 1.5, 40),
            (D.SERIES_AR, True, False, 1.5, 6), (D.SERIES_EN, False, False, 1.4, 30),
            ("More duas on YouTube: @TheLightMisbah", False, False, 1.4, 0)]


def credits_fit(dr, parts):
    sizes = [tuple(int((44 if ar else 30) * k / 100) for _, ar, *_ in parts) for k in range(100, 59, -5)]
    return T.fit_block(dr, parts, sizes)


def slide_credits(data, d, rec):
    img, dr = T.new_frame(ayah_ep(data, d, d["ayahs"][-1]))
    parts = credits_parts(data, rec)
    sz, rows, h = credits_fit(dr, parts)
    T.draw_block(dr, parts, sz, rows, h, (WHITE, MUTED, MUTED, GOLD, GOLD, GOLD, MUTED, MUTED))
    return img


def ref_ar(d):
    """The surah and ayah in Arabic words: the Arabic font has no glyph for "-"."""
    if d["last"] == d["first"]:
        return f"سورة {d['surah_name_ar']}، الآية {d['first']}"
    return f"سورة {d['surah_name_ar']}، الآيتان {d['first']} و{d['last']}"


def cover_layout(dr, d):
    """Largest Arabic size at which the dua (4 rows at most), its transliteration and who made it
    fit the 700 px box. Returns (size, en size, rows, en rows, who rows, height)."""
    for a in range(120, 51, -4):
        en = max(34, a // 2)
        rows_ar = T.ar_rows(dr, d["label_ar"], a, True)
        rows_en = T.en_rows(d["translit"], en, True)
        rows_who = T.ar_rows(dr, d["who_ar"], 48)
        h = (len(rows_ar) * int(a * 1.45) + 30 + len(rows_en) * int(en * 1.35)
             + 50 + len(rows_who) * int(48 * 1.5))
        if len(rows_ar) <= 4 and h <= 700:
            return a, en, rows_ar, rows_en, rows_who, h
    raise T.DoesNotFit


def cover(d):
    """1080 x 1920 cover: lamp, the dua large in gold, its transliteration, who made it, the
    surah and ayah, the series name."""
    img = Image.new("RGB", (T.W, T.H), BG)
    dr = ImageDraw.Draw(img)
    dr.rectangle([32, 32, T.W - 32, T.H - 32], outline=GOLD, width=4)
    draw_lamp(dr, T.W // 2, 260, 300, GOLD)
    a, en, rows_ar, rows_en, rows_who, h = cover_layout(dr, d)
    y = 640 + (700 - h) // 2
    y = T.draw_rows(dr, rows_ar, y, a, GOLD, True, 1.45) + 30
    y = T.draw_rows(dr, rows_en, y, en, WHITE, False, 1.35) + 50
    T.draw_rows(dr, rows_who, y, 48, MUTED, True, 1.5)
    T.draw_rows(dr, [ref_ar(d)], 1400, 56, GOLD, True, 1.5)
    T.draw_rows(dr, [f"{d['surah_name_en']} {D.ref(d)}"], 1490, 38, MUTED, False, 1.4)
    return img


def caption(data, d, rec, repeat=D.REPEAT):
    """First line the hook (the dua and its transliteration), then who made it, the ayah and its
    translation, the hashtags and credits; cut to TikTok's 2,200 characters."""
    who_en = d["who_en"][0].upper() + d["who_en"][1:]
    reciter_tag = "".join(c for c in rec["name_en"] if c.isalnum())
    if repeat == 1:
        recited = f"بصوت القارئ {rec['name_ar']} | Recited by {rec['name_en']}"
    else:
        ar, en = REPEAT_WORDS[repeat]
        recited = f"بصوت القارئ {rec['name_ar']}، مكررا {ar} | Recited {en} by {rec['name_en']}"
    lines = [
        f"{d['label_ar']} | {d['translit']}",
        "",
        f"دعا به {d['who_ar']}، {ref_ar(d)} | {who_en}, {d['surah_name_en']} {D.ref(d)}",
        "",
        *[a["text_ar"] for a in d["ayahs"]],
        "",
        *[f"{a['translation_en']} ({a['key']})" for a in d["ayahs"]],
        "",
        recited,
        "",
        f"#Dua #Rabbana #دعاء #ربنا #Quran #القرآن #Islam #{reciter_tag}",
        "",
        f"Translation of the meanings: {data['translation_edition']}. More duas on YouTube:",
        T.CHANNEL_URL,
    ]
    return "\n".join(lines)[:T.CAPTION_MAX]


def check():
    data = D.load()
    probe = ImageDraw.Draw(Image.new("RGB", (T.W, T.H)))
    bad, split = [], []
    for d in data["duas"]:
        try:
            for a in d["ayahs"]:
                if len(T.slides_ayah(ayah_ep(data, d, a), probe)) > 1:
                    split.append(a["key"])
            translit_size(probe, d["translit"])
            cover_layout(probe, d)
            credits_fit(probe, credits_parts(data, data["reciter"]))
        except T.DoesNotFit:
            bad.append(d["n"])
    print(f"checked {len(data['duas'])} duas; ayah slides split in two: {split or 'none'}; "
          f"do not fit: {bad or 'none'}")
    return 1 if bad else 0


def main():
    if sys.argv[1:] == ["--check"]:
        return check()
    if len(sys.argv) not in (3, 4):
        print(__doc__)
        return 2
    n, out_dir = int(sys.argv[1]), sys.argv[2]
    max_sec = float(sys.argv[3]) if len(sys.argv) == 4 else None
    if not 1 <= n <= LAST:
        raise SystemExit(f"N must be 1 to {LAST}, got {n}")
    if not features.check("raqm"):
        raise SystemExit("Pillow was built without libraqm: install libraqm0 for Arabic shaping")
    data = D.load()
    rec = data["reciter"]
    d = data["duas"][n - 1]
    stem = f"dua_{n:03d}"
    work = os.path.join(out_dir, f"tiktok_frames_{stem}")
    os.makedirs(work, exist_ok=True)

    # Each distinct ayah is downloaded once; the repeats reuse its WAV.
    wav_of = dict(zip([a["key"] for a in d["ayahs"]], S.fetch_ayah_wavs(d, rec, work)))
    repeat = D.REPEAT
    if max_sec is not None:
        recitation = sum(wav_of[a["key"]][1] for a in d["ayahs"])
        repeat = next((r for r in range(D.REPEAT, 0, -1) if r * recitation + CREDITS_SEC <= max_sec), 0)
        if not repeat:
            print(f"Dua {n} runs {recitation + CREDITS_SEC:.0f}s recited once, over {max_sec:g}s; nothing rendered")
            return TOO_LONG
    played = [a for _ in range(repeat) for a in d["ayahs"]]
    slides = []
    for r in range(repeat):
        for a in d["ayahs"]:
            for img, dr, share in ayah_slides(data, d, a):
                if repeat > 1:  # "1 / 1" says nothing
                    T.draw_rows(dr, [f"{r + 1} / {repeat}"], T.COUNTER_Y + 20, 28, MUTED, False, 1.3)
                slides.append((img, wav_of[a["key"]][1] * share))
    slides.append((slide_credits(data, d, rec), CREDITS_SEC))

    concat = []
    for i, (img, dur) in enumerate(slides):
        p = os.path.join(work, f"s{i:02d}.png")
        img.save(p)
        concat.append(f"file '{os.path.abspath(p)}'\nduration {dur:.4f}")
    concat.append(f"file '{os.path.abspath(os.path.join(work, f's{len(slides) - 1:02d}.png'))}'")
    list_path = os.path.join(work, "list.txt")
    with open(list_path, "w") as f:
        f.write("\n".join(concat))
    with open(os.path.join(work, "audio.txt"), "w") as f:
        f.write("\n".join(f"file '{os.path.abspath(wav_of[a['key']][0])}'" for a in played))
    track = os.path.join(work, "recitation.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                    "-i", os.path.join(work, "audio.txt"), "-c", "copy", track], check=True)

    mp4 = os.path.join(out_dir, f"{stem}_tiktok.mp4")
    total = sum(dur for _, dur in slides)
    # The recitation starts with the video; silence under the credits.
    audio_filter = (f"[1:a]{S.LOUDNORM},aformat=sample_rates=44100:channel_layouts=stereo,"
                    f"apad=whole_dur={total:.3f},atrim=end={total:.3f}[a]")
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", list_path,
        "-i", track, "-filter_complex", audio_filter, "-map", "0:v", "-map", "[a]",
        "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart", mp4,
    ], check=True)
    cover(d).save(os.path.join(out_dir, f"{stem}_tiktok_thumb.jpg"), "JPEG", quality=90)
    with open(os.path.join(out_dir, f"{stem}_tiktok.txt"), "w", encoding="utf-8") as f:
        f.write(caption(data, d, rec, repeat))
    print(f"Wrote {mp4} ({total:.0f}s, {len(slides)} slides, recited {repeat} times), cover and caption")
    return 0


if __name__ == "__main__":
    sys.exit(main())
