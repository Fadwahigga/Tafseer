#!/usr/bin/env python3
"""Review helpers for the 99 Names files, the names counterpart of batch_tools.py.

  measure OUT_DIR [FIRST LAST]   draw the explanation, title and hadith slides of every names
                                 file with the real fonts, report any that run into the lower
                                 text, and save the tightest frames to OUT_DIR for a look.
                                 Needs Pillow with libraqm and the Noto fonts: run it in Docker
                                 the way the episode-batch skill does for tafseer batches.
  review                         offline checks over names/*.json: ids 1..99 in order, no gaps,
                                 all pass check_names (which is what checks em dashes and
                                 the 100-character titles).

The measure is the proof; check_names.py's word limits are only the estimate.
"""
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_names  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def files(first=1, last=99):
    out = []
    for p in sorted(glob.glob(os.path.join(ROOT, "names", "[0-9][0-9][0-9].json"))):
        with open(p, encoding="utf-8") as f:
            ep = json.load(f)
        if first <= ep["id"] <= last:
            out.append((p, ep))
    return out


def cmd_measure(out_dir, first=1, last=99):
    import render as R
    import render_names as RN
    os.makedirs(out_dir, exist_ok=True)
    rows, bad = [], []
    for p, ep in files(first, last):
        # explanation slide: the Arabic and English must end above the source line at H-230
        img, d = R.new_frame()
        y = R.draw_ar(d, ep["explanation"]["ar"], 150, 62, R.WHITE)
        y = R.draw_en(d, ep["explanation"]["en"], y + 80, 42, R.WHITE)
        rows.append((y, ep["id"], "explanation"))
        if y > R.H - 230 - 10:
            bad.append((ep["id"], "explanation", y))
        # title slide: the name block must end above the footer at H-220
        img, d = R.new_frame()
        y = R.draw_en(d, f"{ep['id']} / 99", 120, 40, R.MUTED)
        y = R.draw_ar(d, ep["name_ar_vocalised"], y + 60, 160, R.GOLD, line_gap=1.3)
        y = R.draw_en(d, ep["translit"], y + 40, 60, R.WHITE)
        y = R.draw_en(d, ep["rendering_en"], y + 10, 46, R.MUTED)
        if y > R.H - 220 - 10:
            bad.append((ep["id"], "title", y))
        if ep.get("hadith_ref"):
            img, d = R.new_frame()
            y = R.draw_ar(d, ep["hadith_ref"]["text_ar"], 200, 64, R.GOLD, line_gap=1.6)
            y = R.draw_en(d, ep["hadith_ref"]["text_en"], y + 40, 40, R.WHITE)
            if y > R.H - 150 - 10:
                bad.append((ep["id"], "hadith", y))
        if ep.get("ayahs") and len(R.slide_ayah(ep)) > 1:
            bad.append((ep["id"], "ayah split in two", 0))
    rows.sort(reverse=True)
    print(f"slides measured for {len(rows)} names; explanation text must end above {R.H - 230} px")
    print("over the limit:", bad or "none")
    print("tightest explanation slides:", rows[:5])
    for p, ep in files(first, last):
        if ep["id"] in {r[1] for r in rows[:2]} or ep["id"] in {b[0] for b in bad}:
            RN.slide_explanation(ep).save(os.path.join(out_dir, f"explanation_{ep['id']:03d}.png"))
            RN.slide_title(ep).save(os.path.join(out_dir, f"title_{ep['id']:03d}.png"))
    print(f"frames saved in {out_dir}")
    return 1 if bad else 0


def cmd_review():
    problems = []
    seen = []
    for p, ep in files():
        seen.append(ep["id"])
        errs = check_names.check(p)
        problems += [f"{os.path.basename(p)}: {e}" for e in errs]
    expected = list(range(1, len(seen) + 1))
    if seen != expected:
        problems.append(f"ids are {seen[:5]}... expected 1..{len(seen)} without gaps")
    print(f"{len(seen)} names files; problems: {len(problems)}")
    for x in problems:
        print(" -", x)
    return 1 if problems else 0


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("measure", "review"):
        print(__doc__)
        return 2
    if sys.argv[1] == "review":
        return cmd_review()
    out = sys.argv[2] if len(sys.argv) > 2 else "/tmp/names_measure"
    first, last = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (1, 99)
    return cmd_measure(out, first, last)


if __name__ == "__main__":
    sys.exit(main())
