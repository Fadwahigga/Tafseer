#!/usr/bin/env python3
"""Render one 99 Names episode (names/NNN.json) to a landscape MP4, a metadata text file and a
1280x720 thumbnail.

Same look and tools as render.py (which it imports for the frame, fonts, text helpers and the
ayah slide), with the audio a names video needs:

  title slide        the name clip, normal speed, a 0.5 s pause, then the same clip slowed
  explanation slide  silence
  ayah slide         for a name that stands verbatim in the verse: the Quran.com clip of that
                     word, 0.5 s, then the Alafasy recitation of the verse, looping with a 1 s
                     pause and a fade to the end of the video (as in render.py). A verb-form
                     name gets the recitation only; a hadith name has no verse and is silent
                     after the title slide.

Every audio source is normalised to one level and one format before mixing, because the name
clips (Commons, Ogg stereo), the word clips (MP3, 16 or 44.1 kHz) and the recitation (MP3)
come from three recordings. Downloads happen at render time and any failure stops the render.

Environment: NAMES_VIDEO_LICENCE, if set (for example "CC BY-SA 4.0"), adds a licence line for
the video itself to the description. names.yml sets it, since the Commons clips are used
without a CC BY release from their author.

Usage: python scripts/render_names.py names/002.json out/
       python scripts/render_names.py names/002.json out/ --frames-only   (no audio, no network)
"""
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request

from PIL import Image, ImageDraw, features

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import names_audio  # noqa: E402
import render as R  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAUSE_SEC = 0.5
SLOW_TEMPO = 0.7  # atempo factor for the second play of the name clip
LOUDNORM = "loudnorm=I=-16:TP=-1.5:LRA=11"
TARGET_MEAN_DB = -18.0  # for clips too short for loudnorm (under about 3 s)
MAX_DESCRIPTION_BYTES = 4500  # upload_youtube.py cuts at 4900 silently; fail first
HASHTAGS = "#Quran #NamesOfAllah #AsmaUlHusna"

NOTE_TEXT = {
    "name": ("يرد هذا الاسم بلفظه في الآية", "The name appears in this verse"),
    "verb": ("ترد الصفة في الآية فعلاً أو بصيغة مقاربة، لا بلفظ الاسم", "The attribute appears in this verse as a verb or related form, not as the name itself"),
    "hadith": ("لم يرد هذا الاسم في القرآن، والشاهد له حديث", "This name is not in the Quran; a hadith is shown instead"),
}


# ---------------------------------------------------------------------------------------------
# slides


def slide_title(ep):
    img, d = R.new_frame()
    y = R.draw_en(d, f"{ep['id']} / 99", 120, 40, R.MUTED)
    y = R.draw_ar(d, ep["name_ar_vocalised"], y + 60, 160, R.GOLD, line_gap=1.3)
    y = R.draw_en(d, ep["translit"], y + 40, 60, R.WHITE)
    y = R.draw_en(d, ep["rendering_en"], y + 10, 46, R.MUTED)
    y = R.draw_ar(d, "أسماء الله الحسنى", H_BOTTOM(220), 56, R.WHITE)
    R.draw_en(d, "99 Names of Allah", y + 6, 36, R.MUTED)
    return img


def H_BOTTOM(offset):
    return R.H - offset


def slide_explanation(ep):
    img, d = R.new_frame()
    ex = ep["explanation"]
    y = R.draw_ar(d, ex["ar"], 150, 62, R.WHITE)
    d.line([(400, y + 30), (R.W - 400, y + 30)], fill=R.GOLD, width=2)
    y = R.draw_en(d, ex["en"], y + 80, 42, R.WHITE)
    names = " + ".join(s["name_en"] for s in ep["sources"] if s["id"] in ex["source_ids"])
    R.draw_en(d, f"Source: {names}", R.H - 230, 32, R.GOLD, chars=90)
    ar_note, en_note = NOTE_TEXT[ep["ayah_note"]]
    y = R.draw_ar(d, ar_note, R.H - 180, 30, R.MUTED)
    R.draw_en(d, en_note, y + 2, 26, R.MUTED, chars=110)
    return img


def slide_ayah_frames(ep):
    """render.slide_ayah's frame(s) with the word caption added for a verbatim name."""
    frames = R.slide_ayah(ep)
    if ep["ayah_note"] == "name" and ep.get("word_audio"):
        word = " ".join(w["word"] for w in ep["word_audio"])
        # One Arabic line only, under the surah label (which render.slide_ayah puts at H-150):
        # a second English line would run into the frame border at H-40 on long verses. The
        # English wording is on the explanation slide and in the description.
        from PIL import ImageDraw
        d = ImageDraw.Draw(frames[0])
        R.draw_ar(d, f"الاسم كما يُتلى في الآية: {word}", R.H - 102, 28, R.MUTED)
    return frames


def slide_hadith(ep):
    img, d = R.new_frame()
    h = ep["hadith_ref"]
    y = R.draw_ar(d, h["text_ar"], 200, 64, R.GOLD, line_gap=1.6)
    y = R.draw_en(d, h["text_en"], y + 40, 40, R.WHITE)
    R.draw_en(d, f"{h['collection']} {h['number']}, graded {h['grade']}", R.H - 150, 36, R.MUTED, chars=90)
    return img


def slide_sources(ep):
    img, d = R.new_frame()
    y = R.draw_ar(d, "المصادر", 90, 64, R.GOLD)
    for s in ep["sources"]:
        y = R.draw_ar(d, s["name_ar"], y + 14, 44, R.WHITE)
        y = R.draw_en(d, f"{s['name_en']} ({s['author']})", y, 30, R.MUTED)
    ls = ep["list_source"]
    y = R.draw_en(d, f"List of names: {ls['name']}, graded {ls['grade']}", y + 24, 30, R.WHITE, chars=90)
    y = R.draw_en(d, "Scholars differ on the enumeration; the names themselves are from the Quran and the Sunnah",
                  y + 2, 26, R.MUTED, chars=110)
    y = R.draw_en(d, R.CREDIT_EN, y + 20, 32, R.GOLD)
    y = R.draw_ar(d, R.CREDIT_AR, y + 4, 36, R.GOLD)
    credits = [name_clip_credit(ep)]
    if ep.get("word_audio"):
        credits.append(word_clip_credit())
    if ep.get("ayahs"):
        credits.append(R.RECITATION_CREDIT_EN)
    for c in credits:
        y = R.draw_en(d, c, y + 4, 26, R.MUTED, chars=110)
    R.draw_en(d, "The English rendering of the name is the channel's translation. Links in the description",
              R.H - 110, 26, R.MUTED, chars=110)
    return img


def name_clip_credit(ep):
    na = ep["name_audio"]
    if na["kind"] == "url":
        return "Name pronunciation: Quran.com word-by-word recitation"
    return f"Name pronunciation: {na['author']} (Wikimedia Commons, {na['licence']})"


def word_clip_credit():
    reciter = os.environ.get("WORD_RECITER", "").strip()
    return f"Word recitation: {reciter} (Quran.com)" if reciter else "Word recitation: Quran.com word-by-word recitation"


# ---------------------------------------------------------------------------------------------
# audio


def probe_seconds(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         check=True, capture_output=True, text=True)
    return float(out.stdout.strip())


def download(url, path):
    req = urllib.request.Request(url, headers={"User-Agent": names_audio.USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=60) as r, open(path, "wb") as f:
            f.write(r.read())
    except (urllib.error.URLError, OSError) as e:
        raise SystemExit(f"Could not download {url}: {e}")
    if os.path.getsize(path) == 0:
        raise SystemExit(f"Downloaded file is empty: {url}")


def level(src, dst):
    """One format (44.1 kHz stereo WAV) and one loudness for any input clip.

    loudnorm needs about 3 s of audio to measure; a shorter clip gets a measured gain instead."""
    sec = probe_seconds(src)
    if sec >= 3.0:
        filt = f"aformat=sample_rates=44100:channel_layouts=stereo,{LOUDNORM}"
    else:
        out = subprocess.run(["ffmpeg", "-i", src, "-af", "volumedetect", "-f", "null", "-"],
                             capture_output=True, text=True)
        m = re.search(r"mean_volume: ([-\d.]+) dB", out.stderr)
        mean = float(m.group(1)) if m else TARGET_MEAN_DB
        filt = f"aformat=sample_rates=44100:channel_layouts=stereo,volume={TARGET_MEAN_DB - mean:.1f}dB"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-af", filt, "-ar", "44100", "-ac", "2", dst],
                   check=True)
    return probe_seconds(dst)


def name_clip(ep, work):
    """The levelled name clip as WAV, from the committed file or the Quran.com URL."""
    na = ep["name_audio"]
    if na["kind"] == "file":
        src = os.path.join(ROOT, na["file"])
        if not os.path.exists(src):
            raise SystemExit(f"Name clip missing: {na['file']}")
    else:
        src = os.path.join(work, "name_src.mp3")
        download(na["clip_url"], src)
    dst = os.path.join(work, "name.wav")
    return dst, level(src, dst)


def build_audio(ep, work, title_sec, expl_sec, total_sec):
    """Assemble the full track; returns (path, recitation seconds or 0, word seconds or 0)."""
    name_wav, name_sec = name_clip(ep, work)
    inputs, filters, labels = [name_wav], [], []
    # name clip twice: normal, pause, slow
    filters.append(f"[0:a]asplit[n1][n2];[n2]atempo={SLOW_TEMPO}[slow];"
                   f"[n1]apad=pad_dur={PAUSE_SEC}[n1p];[n1p][slow]concat=n=2:v=0:a=1[name]")
    labels.append("[name]")
    ayah_start = title_sec + expl_sec
    word_sec = rec_sec = 0.0
    if ep.get("word_audio"):
        raw, _ = names_audio.fetch_word_clips([w["url"] for w in ep["word_audio"]], work)
        word_wav = os.path.join(work, "word.wav")
        word_sec = level(raw, word_wav)
        inputs.append(word_wav)
        filters.append(f"[{len(inputs) - 1}:a]adelay=delays={int(ayah_start * 1000)}:all=1[word]")
        labels.append("[word]")
    if ep.get("ayahs"):
        raw, _ = R.fetch_recitation(ep["ayahs"], work)
        rec_wav = os.path.join(work, "recitation.wav")
        rec_sec = level(raw, rec_wav)
        inputs.append(rec_wav)
        start = ayah_start + (word_sec + PAUSE_SEC if word_sec else 0.0)
        filters.append(f"[{len(inputs) - 1}:a]apad=pad_dur=1,aloop=loop=-1:size=2147483647,"
                       f"adelay=delays={int(start * 1000)}:all=1,atrim=end={total_sec},"
                       f"afade=t=out:st={total_sec - 1.5}:d=1.5[rec]")
        labels.append("[rec]")
    mix = "".join(labels) + (f"amix=inputs={len(labels)}:normalize=0:duration=longest," if len(labels) > 1 else "")
    filters.append(f"{mix}apad=whole_dur={total_sec},atrim=end={total_sec}[a]")
    out = os.path.join(work, "track.wav")
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for p in inputs:
        cmd += ["-i", p]
    cmd += ["-filter_complex", ";".join(filters), "-map", "[a]", out]
    subprocess.run(cmd, check=True)
    return out, rec_sec, word_sec, name_sec


def title_seconds(name_sec):
    return round(name_sec + PAUSE_SEC + name_sec / SLOW_TEMPO + 1.0, 2)


def thumbnail(ep):
    """1280 x 720 thumbnail, the names counterpart of render.thumbnail: the vocalised name large
    in gold and right-aligned, the transliteration and rendering under it, the series name at
    the bottom, the lamp mark on the right. Sized to stay readable at 320 px wide."""
    img = Image.new("RGB", (R.TH_W, R.TH_H), R.BG)
    d = ImageDraw.Draw(img)
    d.rectangle([24, 24, R.TH_W - 24, R.TH_H - 24], outline=R.GOLD, width=4)
    R.draw_lamp(d, R.TH_W - 130, 48, 250, R.GOLD)
    right = R.TH_W - 250
    max_w = right - 90
    # one line at 180 px, or two lines small enough to take the same height (252 px), so the
    # transliteration and rendering below never reach the series label in the footer
    for size in range(180, 63, -8):
        lines = R.wrap_arabic(d, ep["name_ar_vocalised"], R.font(R.AR_FONT, size), max_w)
        if len(lines) * int(size * 1.4) <= 252:
            break
    fnt = R.font(R.AR_FONT, size)
    y = 70
    for line in lines:
        w = d.textlength(line, font=fnt, direction="rtl", language="ar")
        d.text((right - w, y), line, font=fnt, fill=R.GOLD, direction="rtl", language="ar")
        y += int(size * 1.4)
    fnt = R.font(R.EN_FONT, 64)
    d.text((right - d.textlength(ep["translit"], font=fnt), y + 10), ep["translit"], font=fnt, fill=R.WHITE)
    fnt = R.font(R.EN_FONT, 44)
    d.text((right - d.textlength(ep["rendering_en"], font=fnt), y + 100), ep["rendering_en"], font=fnt, fill=R.MUTED)
    fnt = R.font(R.AR_FONT, 56)
    label = "أسماء الله الحسنى"
    w = d.textlength(label, font=fnt, direction="rtl", language="ar")
    d.text((right - w, R.TH_H - 230), label, font=fnt, fill=R.GOLD, direction="rtl", language="ar")
    fnt = R.font(R.EN_FONT, 40)
    label = f"99 Names of Allah  {ep['id']} / 99"
    d.text((right - d.textlength(label, font=fnt), R.TH_H - 140), label, font=fnt, fill=R.MUTED)
    fnt = R.font(R.EN_FONT, 30)
    d.text((90, R.TH_H - 90), "The Light |", font=fnt, fill=R.MUTED)
    x = 90 + d.textlength("The Light | ", font=fnt)
    d.text((x, R.TH_H - 96), "المصباح", font=R.font(R.AR_FONT, 32), fill=R.MUTED, direction="rtl", language="ar")
    return img


# ---------------------------------------------------------------------------------------------
# metadata


def build_metadata(ep):
    ex, ls = ep["explanation"], ep["list_source"]
    ar_note, en_note = NOTE_TEXT[ep["ayah_note"]]
    body = [f"{ep['title_ar']} | {ep['title_en']}", "",
            f"{ep['name_ar_vocalised']} | {ep['translit']} | {ep['rendering_en']}", "",
            ex["ar"], ex["en"], ""]
    if ep.get("ayahs"):
        body += [ep["ayah_text_ar"], f"{ep['surah_name_en']} {ep['ayahs']} ({ar_note} / {en_note})",
                 f"https://quran.com/{ep['ayahs'].replace(':', '/')}", ""]
    else:
        h = ep["hadith_ref"]
        body += [h["text_ar"], h["text_en"], f"{h['collection']} {h['number']}, graded {h['grade']}: {h['url']}",
                 f"({ar_note} / {en_note})", ""]
    body.append("Sources:")
    body += [f"- {s['name_en']} ({s['author']}): {s['url']}" for s in ep["sources"]]
    body += [f"- List of names: {ls['name']}, graded {ls['grade']}: {ls['url']}", f"  {ls.get('note', '')}".rstrip(), ""]
    na = ep["name_audio"]
    body.append(f"{name_clip_credit(ep)}: {na['url']}")
    if ep.get("word_audio"):
        body.append(word_clip_credit())
    if ep.get("ayahs"):
        body.append(R.RECITATION_CREDIT_EN)
    body.append(R.CREDIT_EN)
    licence = os.environ.get("NAMES_VIDEO_LICENCE", "").strip()
    if licence:
        body.append(f"This video is licensed {licence}")
    body += ["", ep.get("translation_note", ""),
             "This is a condensed explanation from the cited tafsir, not a fatwa. Please read the full sources.",
             "", HASHTAGS]
    text = "\n".join(body)
    if len(text.encode("utf-8")) > MAX_DESCRIPTION_BYTES:
        raise SystemExit(f"Description is {len(text.encode('utf-8'))} bytes, over {MAX_DESCRIPTION_BYTES}")
    return text


# ---------------------------------------------------------------------------------------------


def main():
    args = [a for a in sys.argv[1:] if a != "--frames-only"]
    frames_only = "--frames-only" in sys.argv
    if len(args) != 2:
        print(__doc__)
        return 2
    ep_path, out_dir = args
    if not features.check("raqm"):
        raise SystemExit("Pillow was built without libraqm: install libraqm0 for Arabic shaping")
    with open(ep_path, encoding="utf-8") as f:
        ep = json.load(f)
    name = f"{ep['id']:03d}"
    work = os.path.join(out_dir, f"frames_name_{name}")
    os.makedirs(work, exist_ok=True)

    # frames first; the ayah slide may be two frames for a very long verse (render.slide_ayah)
    frames = [("title", slide_title(ep)), ("explanation", slide_explanation(ep))]
    if ep.get("ayahs"):
        ayah = slide_ayah_frames(ep)
        frames.append(("ayah", ayah[0]))
        if len(ayah) > 1:
            frames.append(("translation", ayah[1]))
    else:
        frames.append(("hadith", slide_hadith(ep)))
    frames.append(("sources", slide_sources(ep)))
    for i, (label, img) in enumerate(frames):
        img.save(os.path.join(work, f"s{i:02d}_{label}.png"))
    if frames_only:
        print(f"Wrote {len(frames)} frames to {work}")
        return 0

    # durations depend on the audio, so level the clips first
    ex = ep["explanation"]
    expl_sec = R.duration_for(ex["ar"], ex["en"])
    name_wav, name_sec = name_clip(ep, work)
    title_sec = title_seconds(name_sec)
    durations = {"title": title_sec, "explanation": expl_sec, "sources": 7.0}
    if ep.get("ayahs"):
        # the recitation length is only known after download; fetch it now for the slide length
        rec_raw, rec_sec = R.fetch_recitation(ep["ayahs"], work)
        word_sec = 0.0
        if ep.get("word_audio"):
            word_raw, word_sec = names_audio.fetch_word_clips([w["url"] for w in ep["word_audio"]], work)
        durations["ayah"] = round((word_sec + PAUSE_SEC if word_sec else 0.0) + rec_sec + 1.5, 2)
        if "translation" in dict(frames):
            durations["translation"] = R.duration_for(ep["translation_en"])
    else:
        h = ep["hadith_ref"]
        durations["hadith"] = R.duration_for(h["text_ar"], h["text_en"])
    total_sec = round(sum(durations[label] for label, _ in frames), 2)

    concat = []
    for i, (label, _) in enumerate(frames):
        p = os.path.abspath(os.path.join(work, f"s{i:02d}_{label}.png"))
        concat.append(f"file '{p}'\nduration {durations[label]}")
    concat.append(f"file '{os.path.abspath(os.path.join(work, f's{len(frames) - 1:02d}_{frames[-1][0]}.png'))}'")
    list_path = os.path.join(work, "list.txt")
    with open(list_path, "w") as f:
        f.write("\n".join(concat))

    track, _, _, _ = build_audio(ep, work, title_sec, expl_sec, total_sec)
    mp4 = os.path.join(out_dir, f"name_{name}.mp4")
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", list_path, "-i", track,
        "-map", "0:v", "-map", "1:a", "-vf", "fps=30,format=yuv420p", "-c:v", "libx264",
        "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", mp4,
    ], check=True)

    meta = os.path.join(out_dir, f"name_{name}_metadata.txt")
    with open(meta, "w", encoding="utf-8") as f:
        f.write(build_metadata(ep))
    # Sidecar next to the video, picked up by upload_youtube.py by name (stem + "_thumb.jpg").
    thumb = os.path.join(out_dir, f"name_{name}_thumb.jpg")
    thumbnail(ep).save(thumb, "JPEG", quality=90)
    print(f"Wrote {mp4} ({total_sec:.0f}s: " + ", ".join(f"{k} {v}" for k, v in durations.items()) + f"), {meta} and {thumb}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
