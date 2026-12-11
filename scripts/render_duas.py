#!/usr/bin/env python3
"""Render one video of the "أدعية الأنبياء والصالحين في القرآن | Duas of the Prophets and the
Righteous in the Quran" playlist from duas/duas.json, recited by Mishary Alafasy: a landscape MP4,
a metadata text file, a tags file and a 1280x720 thumbnail.

Videos 1 to 35 are one dua each: a silent title slide (the dua's opening words, its
transliteration and who says it in the Quran), the ayah slides recited REPEAT times so the dua can
be learnt by ear, then a silent credits slide. Video 36 is all 35 in Quran order, each recited
once, with a timestamp per dua in the description.

Same look and tools as render_surahs.py: each ayah's MP3 is decoded to WAV before joining, so every
slide lasts exactly as long as its recitation.

Usage: python scripts/render_duas.py N OUT_DIR                 (N: 1 to 36)
       python scripts/render_duas.py N OUT_DIR --frames-only   (no audio, no network)
"""
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, features

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R  # noqa: E402
import render_surahs as S  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERIES_AR = "أدعية الأنبياء والصالحين في القرآن"
SERIES_EN = "Duas of the Prophets and the Righteous in the Quran"
ALL_N = 36  # the video of all the duas together
ALL_AR = "أدعية ربنا الأربعون من القرآن"
ALL_EN = "40 Rabbana Duas from the Quran"
REPEAT = 3
REPEAT_AR, REPEAT_EN = "ثلاث مرات", "three times"  # REPEAT in words, for the description
TITLE_SEC = 4.0
CREDITS_SEC = 6.0


def load():
    with open(os.path.join(ROOT, "duas", "duas.json"), encoding="utf-8") as f:
        data = json.load(f)
    if len(data["duas"]) != ALL_N - 1:
        raise SystemExit(f"duas.json has {len(data['duas'])} duas, expected {ALL_N - 1}")
    return data


def ref(d):
    return f"{d['surah']}:{d['first']}" + (f"-{d['last']}" if d["last"] != d["first"] else "")


# ---------------------------------------------------------------------------------------------
# slides


def slide_title(d, rec):
    img, dr = R.new_frame()
    y = R.draw_ar(dr, "دعاء من القرآن الكريم", 130, 46, R.MUTED)
    y = R.draw_ar(dr, d["label_ar"], y + 20, 92, R.GOLD)
    y = R.draw_en(dr, d["translit"], y + 10, 48, R.WHITE)
    y = R.draw_ar(dr, d["who_ar"], y + 40, 52, R.WHITE)
    y = R.draw_en(dr, f"{d['who_en'][0].upper()}{d['who_en'][1:]}, {d['surah_name_en']} {ref(d)}", y + 4, 36, R.MUTED)
    y = R.draw_ar(dr, f"بصوت القارئ {rec['name_ar']}", y + 40, 44, R.WHITE)
    _series_footer(dr)
    return img


def slide_title_all(data, rec):
    img, dr = R.new_frame()
    y = R.draw_ar(dr, ALL_AR, 220, 100, R.GOLD)
    y = R.draw_en(dr, ALL_EN, y + 10, 56, R.WHITE)
    y = R.draw_en(dr, f"{n_ayat(data)} ayat, each recited once, in the order of the Quran", y + 10, 36, R.MUTED)
    y = R.draw_ar(dr, f"بصوت القارئ {rec['name_ar']}", y + 60, 56, R.WHITE)
    R.draw_en(dr, f"Recited by {rec['name_en']}", y + 4, 40, R.MUTED)
    _series_footer(dr)
    return img


def _series_footer(dr):
    y = R.draw_ar(dr, SERIES_AR, R.H - 220, 48, R.GOLD)
    R.draw_en(dr, SERIES_EN, y + 4, 32, R.MUTED)


def slide_ayah_frames(data, d, a):
    ep = dict(ayah_text_ar=a["text_ar"], translation_en=a["translation_en"], surah_name_en=d["surah_name_en"],
              ayahs=a["key"], translation_edition=data["translation_edition"])
    return R.slide_ayah(ep)


def slide_credits(data, rec):
    img, dr = R.new_frame()
    y = R.draw_ar(dr, f"بصوت القارئ {rec['name_ar']}", 200, 60, R.WHITE)
    y = R.draw_en(dr, f"Recitation: {rec['name_en']} (EveryAyah.com)", y + 30, 36, R.MUTED)
    y = R.draw_en(dr, f"Translation of the meanings: {data['translation_edition']}", y + 6, 36, R.MUTED)
    y = R.draw_en(dr, R.CREDIT_EN, y + 30, 36, R.GOLD)
    R.draw_ar(dr, R.CREDIT_AR, y + 6, 42, R.GOLD)
    _series_footer(dr)
    return img


def thumbnail(label_ar, line_en, sub_en):
    """1280 x 720, the names and surahs layout: the dua in gold and right-aligned (two lines at
    most), the transliteration and who says it under it, the series name at the bottom."""
    img = Image.new("RGB", (R.TH_W, R.TH_H), R.BG)
    d = ImageDraw.Draw(img)
    d.rectangle([24, 24, R.TH_W - 24, R.TH_H - 24], outline=R.GOLD, width=4)
    R.draw_lamp(d, R.TH_W - 130, 48, 250, R.GOLD)
    right = R.TH_W - 250
    max_w = right - 90

    def text(s, y, fnt, fill, rtl=False):
        kw = dict(direction="rtl", language="ar") if rtl else {}
        d.text((right - d.textlength(s, font=fnt, **kw), y), s, font=fnt, fill=fill, **kw)

    # The largest size at which the dua fits on two lines at most and leaves about 150px for the two
    # English lines above the series name.
    for size in range(120, 47, -4):
        lines = R.wrap_arabic(d, label_ar, R.font(R.AR_FONT, size), max_w)
        if len(lines) <= 2 and 60 + len(lines) * int(size * 1.5) <= R.TH_H - 360:
            break
    else:
        raise SystemExit(f"Thumbnail: '{label_ar}' does not fit on two lines")
    y = 60
    for line in lines:
        text(line, y, R.font(R.AR_FONT, size), R.GOLD, rtl=True)
        y += int(size * 1.5)
    for s, fill in ((line_en, R.WHITE), (sub_en, R.MUTED)):
        en_size = 44 if fill == R.WHITE else 34
        while d.textlength(s, font=R.font(R.EN_FONT, en_size)) > max_w and en_size > 24:
            en_size -= 2
        text(s, y + 10, R.font(R.EN_FONT, en_size), fill)
        y += int(en_size * 1.5) + 10
    if y > R.TH_H - 210:
        raise SystemExit(f"Thumbnail: the text runs into the series name ({y}px)")
    text(SERIES_AR, R.TH_H - 200, R.font(R.AR_FONT, 44), R.GOLD, rtl=True)
    en_size = 30
    while d.textlength(SERIES_EN, font=R.font(R.EN_FONT, en_size)) > max_w and en_size > 20:
        en_size -= 2
    text(SERIES_EN, R.TH_H - 125, R.font(R.EN_FONT, en_size), R.MUTED)
    fnt = R.font(R.EN_FONT, 30)
    d.text((90, R.TH_H - 80), "The Light |", font=fnt, fill=R.MUTED)
    x = 90 + d.textlength("The Light | ", font=fnt)
    d.text((x, R.TH_H - 86), "المصباح", font=R.font(R.AR_FONT, 32), fill=R.MUTED, direction="rtl", language="ar")
    return img


# ---------------------------------------------------------------------------------------------
# metadata


def title(d, rec):
    if d is None:
        t = f"{ALL_AR} | {ALL_EN} | {rec['name_ar']}"
    else:
        for t in (f"{d['label_ar']} | {d['translit']} | {d['surah_name_en']} {ref(d)} | {rec['name_ar']}",
                  f"{d['label_ar']} | {d['translit']} | {d['surah_name_en']} {ref(d)}",
                  f"{d['label_ar']} | {d['translit']} | {ref(d)}"):
            if len(t) <= 100:
                break
    if len(t) > 100:
        raise SystemExit(f"Title is {len(t)} characters, over YouTube's 100: {t}")
    return t


def clock(sec):
    sec = int(sec)
    return f"{sec // 3600}:{sec // 60 % 60:02d}:{sec % 60:02d}" if sec >= 3600 else f"{sec // 60}:{sec % 60:02d}"


def n_ayat(data):
    """Distinct ayat in the list: 38, more than the 35 entries, since 10:85-86, 25:65-66 and
    40:8-9 are one entry each."""
    return len({a["key"] for x in data["duas"] for a in x["ayahs"]})


def build_metadata(data, d, rec, starts=None):
    """starts: for the video of all the duas, the second each dua begins at (for the timestamps).
    The first dua's chapter starts at 0:00 and covers the title slide: YouTube shows chapters only
    when the first is 0:00 and none is under 10 s, so a separate 4 s intro chapter hid them all.
    Every dua is recited for 12 s or more, so no other chapter is that short."""
    credits = [f"Recitation: {rec['name_en']} (EveryAyah.com)",
               f"Translation of the meanings: {data['translation_edition']}", R.CREDIT_EN, "",
               f"{SERIES_AR} | {SERIES_EN}"]
    tags_line = "#Dua #Rabbana #Quran #" + "".join(c for c in rec["name_en"] if c.isalnum())
    if d is None:
        body = [title(None, rec), "",
                f"أدعية ربنا الأربعون من القرآن الكريم في {n_ayat(data)} آية، بصوت القارئ {rec['name_ar']}، "
                "كل آية مرة واحدة بترتيب المصحف، مع ترجمة معانيها إلى الإنجليزية",
                f"The forty Rabbana duas of the Quran in {n_ayat(data)} ayat, recited once each in the order of "
                f"the Quran by {rec['name_en']}, with the English translation of the meanings", ""]
        body += [f"{clock(0 if k == 0 else s)} {x['label_ar']} ({ref(x)})"
                 for k, (x, s) in enumerate(zip(data["duas"], starts))]
        body += ["", *credits, "", tags_line]
    else:
        link = f"https://quran.com/{d['surah']}/{d['first']}" + (f"-{d['last']}" if d["last"] != d["first"] else "")
        body = [title(d, rec), "",
                f"من أدعية القرآن الكريم، دعا به {d['who_ar']} (سورة {d['surah_name_ar']}، {ref(d)})، "
                f"بصوت القارئ {rec['name_ar']}، مكررا {REPEAT_AR}، مع ترجمة معانيه إلى الإنجليزية",
                f"A dua from the Quran, made by {d['who_en']} ({d['surah_name_en']} {ref(d)}), recited {REPEAT_EN} "
                f"by {rec['name_en']}, with the English translation of the meanings", "",
                *[a["text_ar"] for a in d["ayahs"]], "",
                *[f"{a['translation_en']} ({a['key']})" for a in d["ayahs"]],
                f"{d['surah_name_en']} {ref(d)}: {link}", "", *credits, "", tags_line]
    text = "\n".join(body)
    if len(text.encode("utf-8")) > S.MAX_DESCRIPTION_BYTES:
        raise SystemExit(f"Description is {len(text.encode('utf-8'))} bytes, over {S.MAX_DESCRIPTION_BYTES}")
    return text


def tags(d, rec):
    t = ["Dua", "دعاء", "Rabbana", "ربنا", "Quranic duas", "أدعية قرآنية", "Dua from the Quran", "أدعية من القرآن"]
    if d is None:
        t += [ALL_EN, ALL_AR, "40 Rabbana duas", "Rabbana duas"]
    else:
        t += [d["label_ar"], d["translit"], f"Surah {d['surah_name_en']}", f"سورة {d['surah_name_ar']}"]
    t += [rec["name_en"], rec["name_ar"], f"Dua {rec['name_en']}", "Quran recitation", "تلاوة"]
    return list(dict.fromkeys(t))


# ---------------------------------------------------------------------------------------------


def main():
    args = [a for a in sys.argv[1:] if a != "--frames-only"]
    frames_only = "--frames-only" in sys.argv
    if len(args) != 2:
        print(__doc__)
        return 2
    n, out_dir = int(args[0]), args[1]
    if not 1 <= n <= ALL_N:
        raise SystemExit(f"N must be 1 to {ALL_N}, got {n}")
    if not features.check("raqm"):
        raise SystemExit("Pillow was built without libraqm: install libraqm0 for Arabic shaping")
    data = load()
    rec = data["reciter"]
    d = None if n == ALL_N else data["duas"][n - 1]
    title(d, rec)  # fail on an over-long title now, not after the encode
    stem = f"dua_{n:03d}"
    work = os.path.join(out_dir, f"frames_{stem}")
    os.makedirs(work, exist_ok=True)

    # The recited ayat in play order ((dua, ayah) pairs), then (frame, index into that list or
    # None for a silent slide, share of that ayah's audio).
    if d is None:
        played = [(x, a) for x in data["duas"] for a in x["ayahs"]]
        frames = [(slide_title_all(data, rec), None, 0)]
    else:
        played = [(d, a) for _ in range(REPEAT) for a in d["ayahs"]]
        frames = [(slide_title(d, rec), None, 0)]
    for i, (x, a) in enumerate(played):
        ayah = slide_ayah_frames(data, x, a)
        frames += [(f, i, 1 / len(ayah)) for f in ayah]  # a split verse shares its recitation time
    frames.append((slide_credits(data, rec), None, 0))
    for k, (img, _, _) in enumerate(frames):
        img.save(os.path.join(work, f"s{k:03d}.png"))
    thumb = os.path.join(out_dir, f"{stem}_thumb.jpg")
    if d is None:
        thumbnail(ALL_AR, ALL_EN, f"Recited by {rec['name_en']}").save(thumb, "JPEG", quality=90)
    else:
        thumbnail(d["label_ar"], d["translit"], f"{d['surah_name_en']} {ref(d)}").save(thumb, "JPEG", quality=90)
    if frames_only:
        print(f"Wrote {len(frames)} frames to {work} and {thumb}")
        return 0

    # Each distinct ayah is downloaded once; the repeats reuse its WAV.
    distinct = list(dict.fromkeys(a["key"] for _, a in played))
    wav_of = dict(zip(distinct, S.fetch_ayah_wavs(dict(ayahs=[dict(key=k) for k in distinct]), rec, work)))
    wavs = [wav_of[a["key"]] for _, a in played]
    durations = [TITLE_SEC if i is None and k == 0 else CREDITS_SEC if i is None else wavs[i][1] * share
                 for k, (_, i, share) in enumerate(frames)]
    total = sum(durations)
    starts, t = [], TITLE_SEC  # when each dua's first ayah begins, for the timestamps of video 36
    for i, (x, a) in enumerate(played):
        if a is x["ayahs"][0]:
            starts.append(t)
        t += wavs[i][1]
    concat = [f"file '{os.path.abspath(os.path.join(work, f's{k:03d}.png'))}'\nduration {s:.4f}"
              for k, s in enumerate(durations)]
    concat.append(f"file '{os.path.abspath(os.path.join(work, f's{len(frames) - 1:03d}.png'))}'")
    with open(os.path.join(work, "list.txt"), "w") as f:
        f.write("\n".join(concat))
    with open(os.path.join(work, "audio.txt"), "w") as f:
        f.write("\n".join(f"file '{os.path.abspath(w)}'" for w, _ in wavs))
    track = os.path.join(work, "recitation.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                    "-i", os.path.join(work, "audio.txt"), "-c", "copy", track], check=True)

    mp4 = os.path.join(out_dir, f"{stem}.mp4")
    # The recitation starts when the first ayah slide appears; silence under the title and credits.
    audio_filter = (f"[1:a]{S.LOUDNORM},aformat=sample_rates=44100:channel_layouts=stereo,"
                    f"adelay=delays={int(TITLE_SEC * 1000)}:all=1,apad=whole_dur={total:.3f},atrim=end={total:.3f}[a]")
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(work, "list.txt"),
        "-i", track, "-filter_complex", audio_filter, "-map", "0:v", "-map", "[a]",
        "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-tune", "stillimage",
        "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", mp4,
    ], check=True)

    with open(os.path.join(out_dir, f"{stem}_metadata.txt"), "w", encoding="utf-8") as f:
        f.write(build_metadata(data, d, rec, starts))
    with open(os.path.join(out_dir, f"{stem}_tags.txt"), "w", encoding="utf-8") as f:
        f.write(", ".join(tags(d, rec)))
    print(f"Wrote {mp4} ({total:.0f}s, {len(frames)} slides), metadata, tags and {thumb}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
