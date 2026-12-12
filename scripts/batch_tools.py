#!/usr/bin/env python3
"""Helpers for writing and reviewing a batch of episodes (the episode-batch skill).

  python scripts/batch_tools.py next                 where the series stands and the next range
  python scripts/batch_tools.py dump S A B           print the fetched texts to read before writing
  python scripts/batch_tools.py check S A B          list every quote that is not verbatim in its source
  python scripts/batch_tools.py span S A SRC START END   print the exact source span between two phrases
  python scripts/batch_tools.py review               structure pass over every episode file
  python scripts/batch_tools.py measure [OUT] [FIRST LAST]   measure every slide (run inside Docker)

`measure` needs the render fonts, so run it in the Docker image given in the skill.
"""
import glob
import json
import math
import os
import sys
import textwrap

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

BATCH = 30
AR_CHARS_PER_ROW = 67  # measured: 199 Arabic characters still fit three rows at 62 px, 204 need four


def may_overlap(ar, en):
    """Row arithmetic of slide_line in render.py; the Docker measure is the proof, this is the estimate."""
    ar_rows = math.ceil(len(ar) / AR_CHARS_PER_ROW)
    en_rows = len(textwrap.wrap(en, 64, break_on_hyphens=False))  # as render.wrap_en
    return (170 + ar_rows * 96 + 80 + en_rows * 58 > 880), ar_rows, en_rows


def episodes():
    eps = {}
    for p in sorted(glob.glob(os.path.join(ROOT, "episodes", "*.json"))):
        with open(p, encoding="utf-8") as f:
            eps[int(os.path.splitext(os.path.basename(p))[0])] = json.load(f)
    return eps


def ayah_of(ep):
    s, r = ep["ayahs"].split(":")
    return int(s), int(r.partition("-")[0])


def cmd_next():
    import make_episodes as M
    eps = episodes()
    last_id = max(eps)
    s, a = ayah_of(eps[last_id])
    count = M.get(f"/chapters/{s}")["chapter"]["verses_count"]
    print(f"episodes: {len(eps)} (ids 1 to {last_id}), last ayah {s}:{a}, surah {s} has {count} ayat")
    if a >= count and s == 114:
        print("the series is complete: the last episode is the last ayah of the Quran")
        return
    if a >= count:
        s, a, count = s + 1, 0, M.get(f"/chapters/{s + 1}")["chapter"]["verses_count"]
    first, last = a + 1, min(a + BATCH, count)
    print(f"next batch: {s}:{first} to {s}:{last}  ->  episodes {last_id + 1} to {last_id + last - first + 1}")
    if last - first + 1 < BATCH and s < 114:
        rest = BATCH - (last - first + 1)
        print(f"  (surah {s} ends at {count}; the batch continues with {s + 1}:1 to {s + 1}:{rest})")
    print(f"fetch:  python3 scripts/make_episodes.py fetch {s} {first} {last}")
    print(f"build:  python3 scripts/make_episodes.py build {s} {first} {last}")
    drafts = os.path.join(ROOT, "drafts")
    done = {e["ayahs"] for e in eps.values()}
    pending = sorted(os.path.basename(p)[:-11] for p in glob.glob(os.path.join(drafts, "*.lines.json"))
                     if os.path.basename(p)[:-11].replace("_", ":") not in done)
    if pending:
        print("lines files written but not built yet:", ", ".join(pending))


def cmd_dump(s, a, b):
    seen = {}
    for n in range(a, b + 1):
        with open(os.path.join(ROOT, "drafts", f"{s}_{n}.json"), encoding="utf-8") as f:
            d = json.load(f)
        print(f"==================== {s}:{n} {d['verse']}\nTR: {d['translation']}")
        for sid, src in d["sources"].items():
            t = src["text"]
            if (sid, t) in seen:
                print(f"-------- {sid}: same text as {s}:{seen[(sid, t)]}")
                continue
            seen[(sid, t)] = n
            print(f"-------- {sid} verses {src['verses']} len {len(t)}\n{t}")


def cmd_check(s, a, b):
    import make_episodes as M
    bad = 0
    for n in range(a, b + 1):
        lines_path = os.path.join(ROOT, "drafts", f"{s}_{n}.lines.json")
        if not os.path.exists(lines_path):
            print(f"{s}:{n}: no lines file")
            bad += 1
            continue
        with open(os.path.join(ROOT, "drafts", f"{s}_{n}.json"), encoding="utf-8") as f:
            d = json.load(f)
        with open(lines_path, encoding="utf-8") as f:
            L = json.load(f)
        if not 3 <= len(L["lines"]) <= 5:
            print(f"{s}:{n}: {len(L['lines'])} lines (need 3 to 5)")
            bad += 1
        for k in ("hook_ar", "hook_en"):
            if len(L.get(k, "")) > 60 or "—" in L.get(k, "") or L.get(k, "").endswith("."):
                print(f"{s}:{n}: {k} is over 60 characters, has an em dash or ends with a period")
                bad += 1
        used = set()
        for i, l in enumerate(L["lines"], 1):
            used.update(l["source_ids"])
            over, ar_rows, en_rows = may_overlap(l["ar"], l["en"])
            if over:
                print(f"{s}:{n} line {i}: about {ar_rows} Arabic rows and {en_rows} English rows, may overlap the credit; shorten")
                bad += 1
            if "—" in l["ar"] + l["en"]:
                print(f"{s}:{n} line {i}: em dash")
                bad += 1
            for j, q in enumerate(l["quotes"]):
                if q["source_id"] not in d["sources"]:
                    print(f"{s}:{n} line {i} quote {j}: unknown source {q['source_id']}")
                    bad += 1
                elif M.find_verbatim(q["text"], d["sources"][q["source_id"]]["text"]) is None:
                    print(f"{s}:{n} line {i} quote {j} ({q['source_id']}): not verbatim: {q['text'][:70]}")
                    bad += 1
        missing = set(d["sources"]) - used
        if missing:
            print(f"{s}:{n}: source never used: {', '.join(sorted(missing))}")
            bad += 1
    print(f"problems: {bad}")
    return 1 if bad else 0


def cmd_span(s, a, src, start, end):
    with open(os.path.join(ROOT, "drafts", f"{s}_{a}.json"), encoding="utf-8") as f:
        text = json.load(f)["sources"][src]["text"]
    i = text.find(start)
    if i < 0:
        raise SystemExit(f"start phrase not found in {src}")
    j = text.find(end, i)
    if j < 0:
        raise SystemExit(f"end phrase not found after the start in {src}")
    print(text[i:j + len(end)])


def cmd_review():
    eps = episodes()
    ids = sorted(eps)
    problems = 0
    if ids != list(range(1, len(ids) + 1)):
        print("ids are not contiguous from 1")
        problems += 1
    prev = None
    for i in ids:
        cur = ayah_of(eps[i])
        if prev and not (cur == (prev[0], prev[1] + 1) or (cur[0] == prev[0] + 1 and cur[1] == 1)):
            print(f"verse order break at episode {i}: {prev} -> {cur}")
            problems += 1
        prev = cur
    for i in ids:
        e = eps[i]
        for k in ("title_ar", "title_en"):
            if "—" in e[k] or e[k].endswith("."):
                print(f"episode {i}: {k} has an em dash or trailing period")
                problems += 1
            if len(e[k]) > 100:
                print(f"episode {i}: {k} is over YouTube's 100 characters")
                problems += 1
        for j, l in enumerate(e["summary"], 1):
            if "—" in l["ar"] + l["en"]:
                print(f"episode {i} line {j}: em dash")
                problems += 1
            over, ar_rows, en_rows = may_overlap(l["ar"], l["en"])
            if over:
                print(f"episode {i} line {j}: about {ar_rows} Arabic rows and {en_rows} English rows, "
                      f"may overlap the credit; shorten or measure")
                problems += 1
    print(f"episodes: {len(ids)}, last ayah {prev[0]}:{prev[1]}, problems: {problems}")
    return 1 if problems else 0


def cmd_measure(out, first, last):
    import render as R  # needs Pillow with libraqm and the Noto fonts
    eps = episodes()
    rows = []
    for i in sorted(eps):
        if not first <= i <= last:
            continue
        ep = eps[i]
        for j, l in enumerate(ep["summary"], 1):
            img, d = R.new_frame()
            y = R.draw_ar(d, l["ar"], 170, 62, R.WHITE)
            y = R.draw_en(d, l["en"], y + 80, 42, R.WHITE)
            rows.append((y, i, j))
    rows.sort(reverse=True)
    limit = R.H - 190
    over = [r for r in rows if r[0] > limit - 10]
    print(f"slides measured: {len(rows)} in episodes {first} to {last}; credit line at {limit} px")
    print("over the limit:", over or "none")
    print("worst 6:", rows[:6])
    os.makedirs(out, exist_ok=True)
    for y, i, j in (over or rows[:2]):
        ep = eps[i]
        names = {s["id"]: s["name_en"] for s in ep["sources"]}
        R.slide_line(ep, ep["summary"][j - 1], j, len(ep["summary"]), names).save(
            os.path.join(out, f"line_{i:03d}_{j}.png"))
    longest = max((len(eps[i]["ayah_text_ar"]), i) for i in eps if first <= i <= last)[1]
    _, d = R.new_frame()
    split = [i for i in sorted(eps) if first <= i <= last and not R.ayah_layout(d, eps[i])[4]]
    print("ayah slides split in two (verse, then translation):", split or "none")
    for i in dict.fromkeys([longest, *split]):
        for k, img in enumerate(R.slide_ayah(eps[i]), 1):
            img.save(os.path.join(out, f"ayah_{i:03d}_{k}.png"))
    print(f"frames saved in {out}")
    return 1 if over else 0


def main():
    argv = sys.argv[1:]
    if not argv:
        raise SystemExit(__doc__)
    cmd, args = argv[0], argv[1:]
    if cmd == "next":
        return cmd_next()
    if cmd == "dump":
        return cmd_dump(*(int(x) for x in args[:3]))
    if cmd == "check":
        return cmd_check(*(int(x) for x in args[:3]))
    if cmd == "span":
        return cmd_span(int(args[0]), int(args[1]), args[2], args[3], args[4])
    if cmd == "review":
        return cmd_review()
    if cmd == "measure":
        out = args[0] if args else os.path.join(ROOT, "out", "measure")
        first = int(args[1]) if len(args) > 1 else 1
        last = int(args[2]) if len(args) > 2 else 10 ** 6
        return cmd_measure(out, first, last)
    raise SystemExit(__doc__)


if __name__ == "__main__":
    sys.exit(main() or 0)
