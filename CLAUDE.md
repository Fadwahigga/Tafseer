# Tafseer

## How it works

Read `docs/BEHAVIOR.md` first: what every playlist, script, workflow and state file does,
the scheduler contract and the traps. Whenever a change-log entry changes something it
describes, update it in the same change (a hook reminds you).

## Change log

Entries live in `docs/change-log/<YYYY-MM>.md` (newest first), convention in
`docs/change-log/README.md`. Before changing code, search history with
`grep -rn "<symbol>" docs/change-log/`.

## Episodes

New episodes go through the `episode-batch` skill (`.claude/skills/episode-batch/SKILL.md`): thirty ayat per batch, every slide measured in Docker before commit. Never commit a batch without the review in that skill.
