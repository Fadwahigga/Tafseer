# Change log

One file per month, newest entry first: `docs/change-log/<YYYY-MM>.md`.

Any non-trivial change gets an entry: a bug fixed, a behaviour or contract
changed, a decision taken with a rejected alternative. Renames, formatting and
copy tweaks do not.

Entry format, one bullet, four parts:

```
- **YYYY-MM-DD, <one-line what>.** <Why it was wrong / why this way.>
  Files: `path/one.py`, `path/two.yml`. Trap: <the trap, if there is one.>
```

Write the entry once the change is done and verified, not when it is planned.
State the trap, not just the fix. Correct entries that turn out wrong.
Before changing code, search history: `grep -rn "<symbol>" docs/change-log/`.

The log says what changed and why; `docs/BEHAVIOR.md` says how the project behaves
now. When an entry changes anything that file describes, update it in the same change
(section 14 of that file has the rule).
