#!/usr/bin/env python3
"""Render one Daily & Weekly Surahs video: a surah or passage (surahs/<item>.json) recited in full by
the reciter whose turn it is, to a landscape MP4, a metadata text file, a tags file and a 1280x720
thumbnail.

Same look and tools as render.py (frame, fonts, the ayah slide that shrinks or splits to fit, the
lamp mark). Slides: a silent title slide, then one slide per ayah (the Bismillah first for a whole
surah) shown for exactly as long as its recitation, then a silent credits slide.

Round N of an item is recited by reciter (N - 1) mod len(surahs/reciters.json), so every upload of
the same surah differs from the last one. Each ayah's MP3 is decoded to WAV before joining, so the
slide timings are exact sample counts and do not drift over the 110 ayat of al-Kahf.

Usage: python scripts/render_surahs.py ITEM ROUND OUT_DIR      (ITEM: kahf, mulk, kursi, baqarah_end)
       python scripts/render_surahs.py ITEM ROUND OUT_DIR --frames-only   (no audio, no network)
"""
import http.client
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

from PIL import Image, ImageDraw, features

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERIES_AR = "سور يومية وأسبوعية"
SERIES_EN = "Daily & Weekly Surahs"
TITLE_SEC = 4.0
CREDITS_SEC = 6.0
LOUDNORM = "loudnorm=I=-16:TP=-1.5:LRA=11"  # one level whatever the reciter's recording
MAX_DESCRIPTION_BYTES = 4500  # upload_youtube.py cuts at 4900 silently; fail first
DOWNLOAD_ATTEMPTS = 3
# When each item is read, for the title, the credits slide and the description, with the hadith
# that says so and where it is graded. Checked 2026-12-10: the Bukhari texts against the
# fawazahmed0 hadith edition (English: Muhsin Khan); the al-Kahf and al-Mulk gradings as given on
# IslamQA 10700 and 26240. Their English renderings are the channel's translations.
WHEN = {
    "kahf": dict(
        ar="تُقرأ كل جمعة", en="read every Friday",
        hadith_ar="قال النبي ﷺ: «من قرأ سورة الكهف في يوم الجمعة أضاء له من النور ما بين الجمعتين»",
        ref_ar="رواه الحاكم (2/399) والبيهقي (3/249)، وصححه الألباني في صحيح الجامع (6470)",
        hadith_en='The Prophet (ﷺ) said: "Whoever reads Surah Al-Kahf on Friday, light will shine for him '
                  'between the two Fridays" (the channel\'s translation)',
        ref_en="Al-Hakim (2/399) and al-Bayhaqi (3/249); graded sahih by al-Albani, Sahih al-Jami' 6470"),
    "mulk": dict(
        ar="تُقرأ كل ليلة", en="read every night",
        hadith_ar="عن ابن مسعود رضي الله عنه: «من قرأ تبارك الذي بيده الملك كل ليلة منعه الله بها من عذاب القبر»",
        ref_ar="رواه النسائي في الكبرى (6/179)، وحسنه الألباني في صحيح الترغيب (1475)",
        hadith_en='Ibn Mas\'ud said: "Whoever reads Tabarak alladhi biyadihil-mulk every night, Allah will protect '
                  'him by it from the punishment of the grave" (the channel\'s translation)',
        ref_en="An-Nasa'i, al-Kubra (6/179); graded hasan by al-Albani, Sahih at-Targhib 1475"),
    "kursi": dict(
        ar="قبل النوم", en="before sleep",
        hadith_ar="«إذا أويت إلى فراشك فاقرأ آية الكرسي، لن يزال معك من الله حافظ، ولا يقربك شيطان حتى تصبح»، "
                  "وقال النبي ﷺ: «صدقك وهو كذوب»",
        ref_ar="صحيح البخاري (5010)، من حديث أبي هريرة رضي الله عنه",
        hadith_en='"When you go to your bed, recite Ayat-al-Kursi, for then there will be a guard from Allah who '
                  'will protect you all night long, and Satan will not be able to come near you till dawn." '
                  'The Prophet (ﷺ) said: "He told you the truth although he is a liar"',
        ref_en="Sahih al-Bukhari 5010, narrated by Abu Huraira: https://sunnah.com/bukhari:5010"),
    "baqarah_end": dict(  # the hadith says "in a night", not every night
        ar="تُقرأ في الليل", en="read at night",
        hadith_ar="قال النبي ﷺ: «من قرأ بالآيتين من آخر سورة البقرة في ليلة كفتاه»",
        ref_ar="صحيح البخاري (5009)، من حديث أبي مسعود رضي الله عنه",
        hadith_en='The Prophet (ﷺ) said: "If somebody recited the last two Verses of Surat Al-Baqara at night, '
                  'that will be sufficient for him"',
        ref_en="Sahih al-Bukhari 5009, narrated by Abu Mas'ud: https://sunnah.com/bukhari:5009"),
}


def load(item, rnd):
    path = os.path.join(ROOT, "surahs", f"{item}.json")
    if not os.path.exists(path):
        raise SystemExit(f"No surahs file {path}")
    with open(path, encoding="utf-8") as f:
        it = json.load(f)
    with open(os.path.join(ROOT, "surahs", "reciters.json"), encoding="utf-8") as f:
        reciters = json.load(f)
    expected = it["last"] - it["first"] + 1 + (1 if it["basmala"] else 0)
    if len(it["ayahs"]) != expected:
        raise SystemExit(f"{item}: {len(it['ayahs'])} ayat in the file, expected {expected}")
    if rnd < 1:
        raise SystemExit("ROUND starts at 1")
    return it, reciters[(rnd - 1) % len(reciters)]


def ayah_ref(it):
    s = it["surah"]
    return f"{s}:{it['first']}" + (f"-{it['last']}" if it["last"] != it["first"] else "")


# ---------------------------------------------------------------------------------------------
# slides


def slide_title(it, rec):
    img, d = R.new_frame()
    y = R.draw_ar(d, it["title_ar"], 200, 110, R.GOLD)
    y = R.draw_en(d, it["title_en"], y + 10, 56, R.WHITE)
    y = R.draw_en(d, f"{it['surah_name_en']} {ayah_ref(it)}", y + 10, 40, R.MUTED)
    y = R.draw_ar(d, f"بصوت القارئ {rec['name_ar']}", y + 60, 60, R.WHITE)
    R.draw_en(d, f"Recited by {rec['name_en']}", y + 4, 42, R.MUTED)
    y = R.draw_ar(d, SERIES_AR, R.H - 220, 52, R.GOLD)
    R.draw_en(d, SERIES_EN, y + 4, 34, R.MUTED)
    return img


def slide_ayah_frames(it, a):
    """render.slide_ayah for one ayah: one frame, or the verse then its translation for a verse
    too long to share a frame. The Bismillah is labelled as such, not as al-Fatihah 1:1."""
    if a.get("basmala"):
        name, ref = "Bismillah", ""
    else:
        name, ref = it["surah_name_en"], a["key"]
    ep = dict(ayah_text_ar=a["text_ar"], translation_en=a["translation_en"], surah_name_en=name, ayahs=ref,
              translation_edition=it["translation_edition"])
    return R.slide_ayah(ep)


def slide_credits(it, rec):
    img, d = R.new_frame()
    y = R.draw_ar(d, it["title_ar"], 150, 80, R.GOLD)
    y = R.draw_ar(d, f"بصوت القارئ {rec['name_ar']}", y + 10, 52, R.WHITE)
    y = R.draw_en(d, f"Recitation: {rec['name_en']} (EveryAyah.com)", y + 40, 34, R.MUTED)
    y = R.draw_en(d, f"Translation of the meanings: {it['translation_edition']}", y + 6, 34, R.MUTED)
    y = R.draw_en(d, R.CREDIT_EN, y + 30, 36, R.GOLD)
    y = R.draw_ar(d, R.CREDIT_AR, y + 6, 42, R.GOLD)
    w = WHEN[it["key"]]
    y = R.draw_ar(d, f"{it['title_ar']} {w['ar']}", R.H - 220, 44, R.WHITE)
    R.draw_en(d, f"{it['title_en']}, {w['en']}", y + 4, 32, R.MUTED)
    return img


def thumbnail(it, rec):
    """1280 x 720 thumbnail in the names layout: the title large in gold and right-aligned, the
    English title and the reciter under it, the series name at the bottom, the lamp mark."""
    img = Image.new("RGB", (R.TH_W, R.TH_H), R.BG)
    d = ImageDraw.Draw(img)
    d.rectangle([24, 24, R.TH_W - 24, R.TH_H - 24], outline=R.GOLD, width=4)
    R.draw_lamp(d, R.TH_W - 130, 48, 250, R.GOLD)
    right = R.TH_W - 250
    max_w = right - 90

    def text(s, y, fnt, fill, rtl=False):
        kw = dict(direction="rtl", language="ar") if rtl else {}
        d.text((right - d.textlength(s, font=fnt, **kw), y), s, font=fnt, fill=fill, **kw)

    for size in range(150, 63, -6):  # one line; "خواتيم سورة البقرة" is the widest title
        if d.textlength(it["title_ar"], font=R.font(R.AR_FONT, size), direction="rtl", language="ar") <= max_w:
            break
    text(it["title_ar"], 60, R.font(R.AR_FONT, size), R.GOLD, rtl=True)
    y = 60 + int(size * 1.45)
    en_size = 52
    while d.textlength(it["title_en"], font=R.font(R.EN_FONT, en_size)) > max_w and en_size > 30:
        en_size -= 2
    text(it["title_en"], y, R.font(R.EN_FONT, en_size), R.WHITE)
    text(rec["name_ar"], y + 80, R.font(R.AR_FONT, 60), R.WHITE, rtl=True)
    text(rec["name_en"], y + 180, R.font(R.EN_FONT, 40), R.MUTED)
    text(SERIES_AR, R.TH_H - 200, R.font(R.AR_FONT, 48), R.GOLD, rtl=True)
    text(SERIES_EN, R.TH_H - 120, R.font(R.EN_FONT, 36), R.MUTED)
    fnt = R.font(R.EN_FONT, 30)
    d.text((90, R.TH_H - 90), "The Light |", font=fnt, fill=R.MUTED)
    x = 90 + d.textlength("The Light | ", font=fnt)
    d.text((x, R.TH_H - 96), "المصباح", font=R.font(R.AR_FONT, 32), fill=R.MUTED, direction="rtl", language="ar")
    return img


# ---------------------------------------------------------------------------------------------
# audio


def seconds(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         check=True, capture_output=True, text=True)
    return float(out.stdout.strip())


def download(url, path):
    """One file, with a timeout and three tries: al-Kahf fetches 111 files in a row, and a stalled
    connection must not hold the shared concurrency group for hours."""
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


def fetch_ayah_wavs(it, rec, work):
    """Download each ayah's MP3 for this reciter and decode it to 44.1 kHz stereo WAV.
    Returns [(wav path, seconds)] in slide order; any failure stops the render."""
    out = []
    for a in it["ayahs"]:
        surah, ayah = (int(x) for x in a["key"].split(":"))
        url = f"https://everyayah.com/data/{rec['folder']}/{surah:03d}{ayah:03d}.mp3"
        mp3 = os.path.join(work, f"{surah:03d}{ayah:03d}.mp3")
        download(url, mp3)
        wav = mp3[:-4] + ".wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-ar", "44100", "-ac", "2", wav], check=True)
        out.append((wav, seconds(wav)))
    return out


# ---------------------------------------------------------------------------------------------
# metadata


def title(it, rec):
    w = WHEN[it["key"]]
    t = f"{it['title_ar']} {w['ar']} | {rec['name_ar']} | {it['title_en']}, {w['en']}"
    if len(t) > 100:  # long reciter names on al-Baqarah; the description still says when
        t = f"{it['title_ar']} {w['ar']} | {rec['name_ar']} | {it['title_en']}"
    if len(t) > 100:
        raise SystemExit(f"Title is {len(t)} characters, over YouTube's 100: {t}")
    return t


def build_metadata(it, rec):
    ref = ayah_ref(it)
    w = WHEN[it["key"]]
    link = f"https://quran.com/{it['surah']}" if it["basmala"] else f"https://quran.com/{ref.replace(':', '/')}"
    span = "the whole surah" if it["basmala"] else f"{'ayah' if it['first'] == it['last'] else 'ayat'} {ref}"
    body = [title(it, rec), "",
            f"{it['title_ar']} كاملة بصوت القارئ {rec['name_ar']}، مع ترجمة معانيها إلى الإنجليزية" if it["basmala"]
            else f"{it['title_ar']} بصوت القارئ {rec['name_ar']}، مع ترجمة معانيها إلى الإنجليزية",
            f"{it['title_en']} ({span}) recited by {rec['name_en']}, with the English translation of the meanings",
            f"{it['surah_name_en']} {ref}: {link}", "",
            f"{it['title_ar']} {w['ar']}:", w["hadith_ar"], w["ref_ar"], "",
            f"{it['title_en']}, {w['en']}:", w["hadith_en"], w["ref_en"], "",
            f"Recitation: {rec['name_en']} (EveryAyah.com)",
            f"Translation of the meanings: {it['translation_edition']}",
            R.CREDIT_EN, "",
            "#Quran #" + "".join(c for c in it["title_en"] if c.isalnum()) + " #" + "".join(c for c in rec["name_en"] if c.isalnum())]
    text = "\n".join(body)
    if len(text.encode("utf-8")) > MAX_DESCRIPTION_BYTES:
        raise SystemExit(f"Description is {len(text.encode('utf-8'))} bytes, over {MAX_DESCRIPTION_BYTES}")
    return text


def tags(it, rec):
    t = ["Quran", "القرآن الكريم", it["title_en"], it["title_ar"], f"{it['title_en']} {rec['name_en']}",
         f"{it['title_ar']} {rec['name_ar']}", rec["name_en"], rec["name_ar"], f"Surah {it['surah_name_en']}",
         f"سورة {it['surah_name_ar']}", "Quran recitation", "تلاوة", "Quran with English translation"]
    return list(dict.fromkeys(t))


# ---------------------------------------------------------------------------------------------


def main():
    args = [a for a in sys.argv[1:] if a != "--frames-only"]
    frames_only = "--frames-only" in sys.argv
    if len(args) != 3:
        print(__doc__)
        return 2
    item, rnd, out_dir = args[0], int(args[1]), args[2]
    if not features.check("raqm"):
        raise SystemExit("Pillow was built without libraqm: install libraqm0 for Arabic shaping")
    it, rec = load(item, rnd)
    title(it, rec)  # fail on an over-long title now, not after a long encode
    stem = f"surah_{item}_{rnd:03d}"
    work = os.path.join(out_dir, f"frames_{stem}")
    os.makedirs(work, exist_ok=True)

    # (frame, index into it["ayahs"] or None for a silent slide, share of that ayah's audio)
    frames = [(slide_title(it, rec), None, 0)]
    for i, a in enumerate(it["ayahs"]):
        ayah = slide_ayah_frames(it, a)
        frames += [(f, i, 1 / len(ayah)) for f in ayah]  # a split verse shares its recitation time
    frames.append((slide_credits(it, rec), None, 0))
    for n, (img, _, _) in enumerate(frames):
        img.save(os.path.join(work, f"s{n:03d}.png"))
    thumb = os.path.join(out_dir, f"{stem}_thumb.jpg")
    thumbnail(it, rec).save(thumb, "JPEG", quality=90)
    split = sum(1 for _, i, share in frames if i is not None and share < 1) // 2
    if frames_only:
        print(f"Wrote {len(frames)} frames to {work} ({split} verse(s) split over two frames) and {thumb}")
        return 0

    wavs = fetch_ayah_wavs(it, rec, work)
    durations = [TITLE_SEC if i is None and n == 0 else CREDITS_SEC if i is None else wavs[i][1] * share
                 for n, (_, i, share) in enumerate(frames)]
    total = sum(durations)
    concat = [f"file '{os.path.abspath(os.path.join(work, f's{n:03d}.png'))}'\nduration {d:.4f}"
              for n, d in enumerate(durations)]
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
    audio_filter = (f"[1:a]{LOUDNORM},aformat=sample_rates=44100:channel_layouts=stereo,"
                    f"adelay=delays={int(TITLE_SEC * 1000)}:all=1,apad=whole_dur={total:.3f},atrim=end={total:.3f}[a]")
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(work, "list.txt"),
        "-i", track, "-filter_complex", audio_filter, "-map", "0:v", "-map", "[a]",
        "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-tune", "stillimage",
        "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", mp4,
    ], check=True)

    with open(os.path.join(out_dir, f"{stem}_metadata.txt"), "w", encoding="utf-8") as f:
        f.write(build_metadata(it, rec))
    with open(os.path.join(out_dir, f"{stem}_tags.txt"), "w", encoding="utf-8") as f:
        f.write(", ".join(tags(it, rec)))
    print(f"Wrote {mp4} ({total:.0f}s, {len(frames)} slides, {split} split verse(s)), "
          f"reciter {rec['name_en']}, metadata, tags and {thumb}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
