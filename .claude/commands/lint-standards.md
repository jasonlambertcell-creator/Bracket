---
description: Run the standards linter and refresh docs/standards-lint.md
---

Run `python3 scripts/lint_standards.py --md docs/standards-lint.md`.

Report a short summary: total finding count, broken down by rule category. Do not treat every
line as a confirmed defect — per the script's own docstring, this is a heuristic aid, not a
verdict. Specifically:

- Any `target-condition` hit needs a manual read of the quoted context: the deck has at least one
  deliberate, correct use of the word "Target" (teaching that it's a retired term), which is not
  a defect.
- `unsourced-claim` hits are the noisiest category by design — many will be fine in context (a
  citation earlier in the same section, an implied standard from the divider slide). Don't
  report these as a flat defect count without noting that most need human judgment.
- `stale-revision` and `designation-variant` hits are close to unambiguous — treat these as real
  findings worth fixing unless there's a clear reason not to.

If `docs/standards-lint.md` changed, say so plainly rather than silently overwriting; this file
is meant to be a readable record of the last lint run, not a throwaway.
