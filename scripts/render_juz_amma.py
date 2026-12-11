#!/usr/bin/env python3
"""Render one video of the "حفظ جزء عم للمبتدئين | Juz Amma Memorization for Beginners" playlist from juz_amma/juz_amma.json: a landscape MP4, a metadata text file, a tags file
and a 1280x720 thumbnail.

Video n is surah 115 - n (An-Nas first). Recited by al-Husary in his teaching recitation (Muallim),
whose every ayah file ends with a pause of about three seconds for the learner to repeat. Slides: a
silent title slide, the Bismillah once, every ayah REPEAT times in a row (each slide says which
repetition it is), a silent slide announcing the whole surah, the Bismillah and the whole surah once,
then a silent credits slide.

Same look and tools as render_duas.py: each ayah's MP3 is decoded to WAV before joining, so every
slide lasts exactly as long as its recitation.

Usage: python scripts/render_juz_amma.py N OUT_DIR                 (N: 1 to 37)
       python scripts/render_juz_amma.py N OUT_DIR --frames-only   (no audio, no network)
"""
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, features

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R  # noqa: E402
import render_surahs as S  # noqa: E402
from make_juz_amma import REPAIRED  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERIES_AR = "حفظ جزء عم للمبتدئين"
SERIES_EN = "Juz Amma Memorization for Beginners"
COUNT = 37
REPEAT = 3
TITLE_SEC = 4.0
PART_SEC = 3.0  # the silent slide before the whole surah
CREDITS_SEC = 6.0
MIN_CHAPTER_SEC = 10  # YouTube ignores every chapter of a video when one is shorter than this


def load():
    with open(os.path.join(ROOT, "juz_amma", "juz_amma.json"), encoding="utf-8") as f:
        data = json.load(f)
    if len(data["surahs"]) != COUNT:
        raise SystemExit(f"juz_amma.json has {len(data['surahs'])} surahs, expected {COUNT}")
    return data


# ---------------------------------------------------------------------------------------------
# slides


def _series_footer(dr):
    y = R.draw_ar(dr, SERIES_AR, R.H - 220, 48, R.GOLD)
    R.draw_en(dr, SERIES_EN, y + 4, 32, R.MUTED)


def slide_title(s, rec):
    img, dr = R.new_frame()
    y = R.draw_ar(dr, f"سورة {s['surah_name_ar']}", 150, 110, R.GOLD)
    y = R.draw_en(dr, f"Surah {s['surah_name_en']} ({s['meaning_en']})", y + 10, 52, R.WHITE)
    y = R.draw_ar(dr, f"كل آية {REPEAT} مرات، ثم السورة كاملة", y + 50, 52, R.WHITE)
    y = R.draw_en(dr, f"Each ayah {REPEAT} times, then the whole surah", y + 4, 38, R.MUTED)
    y = R.draw_ar(dr, f"بصوت الشيخ {rec['name_ar']}", y + 40, 44, R.WHITE)
    _series_footer(dr)
    return img


def slide_part(s):
    img, dr = R.new_frame()
    y = R.draw_ar(dr, f"سورة {s['surah_name_ar']} كاملة", 330, 100, R.GOLD)
    R.draw_en(dr, f"Now the whole of Surah {s['surah_name_en']}", y + 10, 52, R.WHITE)
    _series_footer(dr)
    return img


def corner_labels(img, ar, en):
    """The repetition count in the top band above the ayah: Arabic on the right, English on the left."""
    dr = ImageDraw.Draw(img)
    fnt = R.font(R.AR_FONT, 34)
    dr.text((R.W - 90 - dr.textlength(ar, font=fnt, direction="rtl", language="ar"), 52), ar, font=fnt,
            fill=R.GOLD, direction="rtl", language="ar")
    dr.text((90, 62), en, font=R.font(R.EN_FONT, 30), fill=R.MUTED)
    return img


def slide_ayah_frames(data, s, a, ar=None, en=None):
    """render.slide_ayah for one ayah, with the repetition count in the corners when given. The
    Bismillah is labelled as such, not as al-Fatihah 1:1."""
    name, ref = ("Bismillah", "") if a.get("basmala") else (s["surah_name_en"], a["key"])
    ep = dict(ayah_text_ar=a["text_ar"], translation_en=a["translation_en"], surah_name_en=name, ayahs=ref,
              translation_edition=data["translation_edition"])
    frames = R.slide_ayah(ep)
    return [corner_labels(f, ar, en) for f in frames] if ar else frames


def slide_credits(data, rec):
    img, dr = R.new_frame()
    y = R.draw_ar(dr, f"بصوت الشيخ {rec['name_ar']}", 200, 56, R.WHITE)
    y = R.draw_en(dr, f"Recitation: {rec['name_en']} (EveryAyah.com)", y + 30, 36, R.MUTED)
    y = R.draw_en(dr, f"Translation of the meanings: {data['translation_edition']}", y + 6, 36, R.MUTED)
    y = R.draw_en(dr, R.CREDIT_EN, y + 30, 36, R.GOLD)
    R.draw_ar(dr, R.CREDIT_AR, y + 6, 42, R.GOLD)
    _series_footer(dr)
    return img


def thumbnail(s):
    """1280 x 720, the duas and surahs layout: the surah name large in gold and right-aligned, the
    English name and the repetition under it, the series name at the bottom, the lamp mark."""
    img = Image.new("RGB", (R.TH_W, R.TH_H), R.BG)
    d = ImageDraw.Draw(img)
    d.rectangle([24, 24, R.TH_W - 24, R.TH_H - 24], outline=R.GOLD, width=4)
    R.draw_lamp(d, R.TH_W - 130, 48, 250, R.GOLD)
    right = R.TH_W - 250
    max_w = right - 90

    def text(t, y, fnt, fill, rtl=False):
        kw = dict(direction="rtl", language="ar") if rtl else {}
        d.text((right - d.textlength(t, font=fnt, **kw), y), t, font=fnt, fill=fill, **kw)

    name = f"سورة {s['surah_name_ar']}"
    for size in range(150, 63, -6):  # one line
        if d.textlength(name, font=R.font(R.AR_FONT, size), direction="rtl", language="ar") <= max_w:
            break
    text(name, 60, R.font(R.AR_FONT, size), R.GOLD, rtl=True)
    y = 60 + int(size * 1.45)
    for t, en_size, fill in ((f"Surah {s['surah_name_en']}", 52, R.WHITE),
                             (f"Each ayah {REPEAT} times for memorization", 36, R.MUTED)):
        while d.textlength(t, font=R.font(R.EN_FONT, en_size)) > max_w and en_size > 24:
            en_size -= 2
        text(t, y, R.font(R.EN_FONT, en_size), fill)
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


def title(s):
    ar, en = f"سورة {s['surah_name_ar']}", f"Surah {s['surah_name_en']}"
    # Not "for kids": the videos go up as not made for kids (decided 2026-12-11), so the wording
    # must not say children are the audience.
    for t in (f"{ar} مكررة للحفظ | {en} Memorization, Each Ayah {REPEAT} Times | الحصري المعلم",
              f"{ar} مكررة للحفظ | {en} Memorization, Each Ayah {REPEAT} Times",
              f"{ar} مكررة للحفظ | {en} Memorization"):
        if len(t) <= 100:
            return t
    raise SystemExit(f"Title is {len(t)} characters, over YouTube's 100: {t}")


def clock(sec):
    sec = int(sec)
    return f"{sec // 60}:{sec % 60:02d}"


def chapters(ayah_at, whole_at):
    """The description's timestamps: one per ayah of the memorization part (the first one at 0:00,
    covering the title and the Bismillah), then the whole surah. YouTube shows chapters only when
    the first is 0:00, there are at least three and each lasts MIN_CHAPTER_SEC or more, so an ayah
    whose repetitions end sooner shares the chapter of the ayah before it."""
    out = [(0, 1)]
    for k, t in enumerate(ayah_at[1:], start=2):
        if t - out[-1][0] >= MIN_CHAPTER_SEC and whole_at - t >= MIN_CHAPTER_SEC:
            out.append((t, k))
    return out + [(whole_at, None)]


def chapter_lines(marks, n_ayat):
    lines = []
    for (t, k), (_, nxt) in zip(marks, marks[1:] + [(None, None)]):
        last = (nxt or n_ayat + 1) - 1
        if k is None:
            lines.append(f"{clock(t)} السورة كاملة | The whole surah")
        elif last == k:
            lines.append(f"{clock(t)} الآية {k} | Ayah {k}")
        else:
            lines.append(f"{clock(t)} الآيات {k} إلى {last} | Ayat {k} to {last}")
    return lines


def build_metadata(data, s, rec, marks):
    """marks: chapters(), (second, ayah number or None for the whole surah)."""
    n_ayat = len(s["ayahs"])
    body = [title(s), "",
            f"حفظ سورة {s['surah_name_ar']} للمبتدئين: كل آية تُكرر {REPEAT} مرات بصوت الشيخ {rec['name_ar']}، "
            "مع وقفة بعد كل آية لترديدها، ثم السورة كاملة، مع ترجمة معانيها إلى الإنجليزية",
            f"Learn Surah {s['surah_name_en']} ({s['meaning_en']}, {n_ayat} ayat) by heart: each ayah recited "
            f"{REPEAT} times by {rec['name_en']}, with a pause after each one to repeat it, then the whole surah, "
            "with the English translation of the meanings", "",
            *chapter_lines(marks, n_ayat), "",
            f"Surah {s['surah_name_en']}: https://quran.com/{s['surah']}", "",
            f"Recitation: {rec['name_en']} (EveryAyah.com)",
            f"Translation of the meanings: {data['translation_edition']}", R.CREDIT_EN, "",
            f"{SERIES_AR} | {SERIES_EN}", "",
            "#JuzAmma #QuranMemorization #Quran #" + "".join(c for c in s["surah_name_en"] if c.isalnum())]
    text = "\n".join(body)
    if len(text.encode("utf-8")) > S.MAX_DESCRIPTION_BYTES:
        raise SystemExit(f"Description is {len(text.encode('utf-8'))} bytes, over {S.MAX_DESCRIPTION_BYTES}")
    return text


def tags(s, rec):
    t = ["Juz Amma", "جزء عم", "Quran memorization", "حفظ القرآن", "Hifz", "تحفيظ القرآن",
         f"Surah {s['surah_name_en']}", f"سورة {s['surah_name_ar']}",
         f"Surah {s['surah_name_en']} memorization", f"سورة {s['surah_name_ar']} مكررة",
         "Husary", "الحصري", "المصحف المعلم", "Quran with English translation"]
    return list(dict.fromkeys(t))


# ---------------------------------------------------------------------------------------------


def main():
    args = [a for a in sys.argv[1:] if a != "--frames-only"]
    frames_only = "--frames-only" in sys.argv
    if len(args) != 2:
        print(__doc__)
        return 2
    n, out_dir = int(args[0]), args[1]
    if not 1 <= n <= COUNT:
        raise SystemExit(f"N must be 1 to {COUNT}, got {n}")
    if not features.check("raqm"):
        raise SystemExit("Pillow was built without libraqm: install libraqm0 for Arabic shaping")
    data = load()
    rec = data["reciter"]
    s = data["surahs"][n - 1]
    title(s)  # fail on an over-long title now, not after the encode
    stem = f"juz_amma_{n:03d}"
    work = os.path.join(out_dir, f"frames_{stem}")
    os.makedirs(work, exist_ok=True)

    # The recited ayat in play order, then (frame, index into that list or None for a silent slide,
    # share of that ayah's audio, silent seconds).
    basmala, ayahs = data["basmala"], s["ayahs"]
    played = [basmala] + [a for a in ayahs for _ in range(REPEAT)] + [basmala] + ayahs
    frames = [(slide_title(s, rec), None, 0, TITLE_SEC)]
    whole_from = 1 + REPEAT * len(ayahs)  # index in played where the whole surah begins
    for i, a in enumerate(played):
        if i == whole_from:
            frames.append((slide_part(s), None, 0, PART_SEC))
        if 0 < i < whole_from:
            k, r = divmod(i - 1, REPEAT)
            ar = f"الآية {k + 1} من {len(ayahs)}، التكرار {r + 1} من {REPEAT}"  # the Arabic font has no "|"
            en = f"Ayah {k + 1} of {len(ayahs)}  |  Repetition {r + 1} of {REPEAT}"
        elif i > whole_from:
            ar, en = "السورة كاملة", "The whole surah"
        else:
            ar = en = None
        ayah = slide_ayah_frames(data, s, a, ar, en)
        frames += [(f, i, 1 / len(ayah), 0) for f in ayah]  # a split verse shares its recitation time
    frames.append((slide_credits(data, rec), None, 0, CREDITS_SEC))
    for k, (img, _, _, _) in enumerate(frames):
        img.save(os.path.join(work, f"s{k:03d}.png"))
    thumb = os.path.join(out_dir, f"{stem}_thumb.jpg")
    thumbnail(s).save(thumb, "JPEG", quality=90)
    if frames_only:
        print(f"Wrote {len(frames)} frames to {work} and {thumb}")
        return 0

    # Each distinct ayah is downloaded once; the repeats reuse its WAV. A damaged file is taken from
    # its repaired copy in the repo instead (make_juz_amma.REPAIRED).
    distinct = [k for k in dict.fromkeys(a["key"] for a in played) if k not in REPAIRED]
    wav_of = dict(zip(distinct, S.fetch_ayah_wavs(dict(ayahs=[dict(key=k) for k in distinct]), rec, work)))
    for key in dict.fromkeys(a["key"] for a in played if a["key"] in REPAIRED):
        wav = os.path.join(work, key.replace(":", "_") + "_repaired.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", REPAIRED[key], "-ar", "44100", "-ac", "2", wav],
                       check=True)
        wav_of[key] = (wav, S.seconds(wav))
    wavs = [wav_of[a["key"]] for a in played]
    durations = [silent if i is None else wavs[i][1] * share for _, i, share, silent in frames]
    total = sum(durations)
    whole_at = TITLE_SEC + sum(w for _, w in wavs[:whole_from])  # when the whole-surah slide appears
    ayah_at = [TITLE_SEC + sum(w for _, w in wavs[:1 + REPEAT * k]) for k in range(len(ayahs))]  # first repetitions

    concat = [f"file '{os.path.abspath(os.path.join(work, f's{k:03d}.png'))}'\nduration {d:.4f}"
              for k, d in enumerate(durations)]
    concat.append(f"file '{os.path.abspath(os.path.join(work, f's{len(frames) - 1:03d}.png'))}'")
    with open(os.path.join(work, "list.txt"), "w") as f:
        f.write("\n".join(concat))
    # The audio track follows the slides: silence under the part slide between the two halves.
    gap = os.path.join(work, "part_gap.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                    "-t", f"{PART_SEC}", "-c:a", "pcm_s16le", gap], check=True)
    track_files = [w for w, _ in wavs[:whole_from]] + [gap] + [w for w, _ in wavs[whole_from:]]
    with open(os.path.join(work, "audio.txt"), "w") as f:
        f.write("\n".join(f"file '{os.path.abspath(w)}'" for w in track_files))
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
        f.write(build_metadata(data, s, rec, chapters(ayah_at, whole_at)))
    with open(os.path.join(out_dir, f"{stem}_tags.txt"), "w", encoding="utf-8") as f:
        f.write(", ".join(tags(s, rec)))
    print(f"Wrote {mp4} ({total:.0f}s, {len(frames)} slides), metadata, tags and {thumb}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
