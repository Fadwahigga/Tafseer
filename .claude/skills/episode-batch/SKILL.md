---
name: episode-batch
description: Write, build, review and commit the next batch of thirty tafsir episodes for this repo, resuming from wherever the last session stopped. Use when asked to continue, add, write or review episodes.
---

# Episode batch

One batch is thirty ayat, in order, continuing from the last episode file. The
state lives in `episodes/` (committed) and `drafts/` (ignored by git), so any
session can pick up where the last one stopped. Do the steps in order and do
not skip the review: the videos publish to YouTube automatically, five a day,
with nobody watching.

Rules that hold throughout: everything is free (Quran Foundation API, no keys);
no em dashes anywhere; no trailing period in titles; never print secrets; the
user pushes, you do not (say `! git push origin main` at the end).

## 1. Where are we

```
python3 scripts/batch_tools.py next
```

It prints the last episode, the next range, the exact fetch and build commands,
and any lines files already written but not yet built (a session that stopped
mid-batch). If lines files are pending, continue from step 4 for those ayat.
If a surah ends inside the batch, do the rest of the batch in the next surah
with a second fetch and build.

## 2. Fetch

```
python3 scripts/make_episodes.py fetch SURAH FIRST LAST
```

One draft per ayah with the Uthmani text, Saheeh International, al-Sa'di
(Arabic) and Ibn Kathir abridged (English); al-Muyassar replaces a source that
is missing or shorter than 100 characters. A 404 from a tafsir endpoint is
treated as empty text. Watch the printed lengths.

## 3. Read every source text

```
python3 scripts/batch_tools.py dump SURAH FIRST LAST > /tmp/dump.txt
```

Read the whole dump (it prints each grouped Ibn Kathir text once). Check that
each al-Sa'di segment is actually about its ayah: the API sometimes returns a
neighbouring paragraph (2:108 and 2:110 got his naskh paragraph from 2:106,
2:122 and 2:123 got his 2:121 paragraph). Length alone proves nothing. For a
mis-segmented draft, replace that source with al-Muyassar by hand:

```python
import json, sys; sys.path.insert(0, "scripts"); import make_episodes as M
n = 108; p = f"drafts/2_{n}.json"; d = json.load(open(p, encoding="utf-8"))
t = M.get(f"/tafsirs/{M.TAFSIRS['muyassar']['api_id']}/by_ayah/2:{n}")["tafsir"]
d["sources"].pop("saadi")
d["sources"] = {"muyassar": dict(text=M.strip_html(t.get("text") or ""), verses=sorted(t.get("verses", {}).keys())), **d["sources"]}
json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
```

## 4. Write the lines

One `drafts/S_A.lines.json` per ayah:

```json
{"hook_ar": "...", "hook_en": "...",
 "lines": [{"ar": "...", "en": "...", "source_ids": ["saadi", "ibn_kathir"],
            "quotes": [{"source_id": "saadi", "text": "exact passage"},
                       {"source_id": "ibn_kathir", "text": "exact passage"}]}]}
```

- 3 to 5 lines per ayah. Each line is a faithful condensation of the quoted
  passages, in the channel's own Arabic and English. Both sources must be used
  somewhere in the episode.
- Every quote is copied verbatim from the dump: same commas (`,` and `،` are
  different), same brackets, same spelling. Diacritics and whitespace are
  ignored, nothing else. Avoid passages with hyphens or quotation marks. If a
  quote fails, print the exact span and paste it:
  `python3 scripts/batch_tools.py span SURAH AYAH saadi "start phrase" "end phrase"`.
- Attribute sayings to who said them in the source (Ibn Abbas, Qatadah, a
  hadith). Keep "or" as "or" (not "and") when the source hedges.
- Keep an Arabic line under about 185 characters and an English line under
  about 250. The summary slide has no auto-fit: 170 + Arabic rows x 96 + 80 +
  English rows x 58 must stay under 880 px, and four Arabic rows with five
  English rows overlaps the credit. `check` and `review` estimate the rows;
  the Docker measure in step 6 is the proof.
- Hooks are short titles: `hook_ar | تفسير SURAH (AYAH)`.
- Write all thirty in one Python heredoc using a helper
  `L(ar, en, ids, *quotes)`, then:

```
python3 scripts/batch_tools.py check SURAH FIRST LAST
```

Fix every reported problem before building.

## 5. Build

```
python3 scripts/make_episodes.py build SURAH FIRST LAST
python3 scripts/check_sources.py episodes/*.json | grep -vc '^OK'      # must print 0
```

Build stops at the first failing quote and skips ayat that already have an
episode, so fix and rerun the same command. Episode numbers always continue
from the highest existing file: a middle episode cannot be rebuilt. To change
a built episode, edit `episodes/NNN.json` and the drafts lines file together,
then run `check_sources.py` on that file.

## 6. Review (every batch, before commit)

1. `python3 scripts/batch_tools.py review` (ids, verse order, titles, em
   dashes, row arithmetic). Must end with `problems: 0`.
2. Measure every slide with the real fonts, from the repo root:

```
S=/tmp/measure; mkdir -p $S
docker run --rm -v "$PWD":/w:ro -v "$S":/s python:3.12-bookworm bash -c \
  "apt-get -qq update >/dev/null && apt-get -qq install -y libraqm0 fonts-noto-core fonts-noto-ui-core >/dev/null 2>&1 \
   && pip -q install Pillow >/dev/null 2>&1 && cd /w && python3 scripts/batch_tools.py measure /s FIRST_ID LAST_ID"
```

   `over the limit` must be `none` (the command exits 1 otherwise). Look at the saved frames (the two
   tightest line slides and the longest ayah slide) with the Read tool.
   Shorten any line that is over or that wraps badly, then re-measure.
3. Reread all thirty episodes against the dump. Fix loose paraphrases, wrong
   attributions and anything that contradicts the quote on the same slide.
4. Add an entry at the top of `docs/change-log/<YYYY-MM>.md` (format in
   `docs/change-log/README.md`): range, checks run, what was fixed, any trap.
5. Commit: `Episodes N to M (Al-Baqarah A to B), reviewed`, ending with the
   attribution line the session asks for. Then tell the user to run
   `! git push origin main` and report: coverage date at five a day
   (episodes remaining / 5 from today), what was fixed, the next range.

Ask before starting the next batch unless the user has already said to keep
going.
