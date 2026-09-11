---
description: The pre-teach check — render, lint, and a full room-reviewer pass over every slide
---

This is the check to run before actually teaching the deck. Full deck, not a section — do all
three steps in order:

1. **Render**: `python3 scripts/render_slides.py`. Report the slide count and confirm it matches
   `docs/inventory.md` (134); if it doesn't, the deck has changed since the inventory was last
   written and `docs/inventory.md` needs a refresh, not just a render.
2. **Lint**: `python3 scripts/lint_standards.py --md docs/standards-lint.md`. Report the finding
   count by category, same caveats as `/lint-standards` (most `unsourced-claim` hits need human
   judgment; `target-condition` has one known legitimate use in this deck already).
3. **Room review**: run the `room-reviewer` subagent over the full set of rendered slides (not
   just a sample) and refresh `docs/visual-audit.md` with its findings — merge with, don't
   silently discard, defects already on record there that are still present. Note explicitly
   which previously-found defects (see `docs/visual-audit.md`) are now fixed vs. still open.

Finish with a short "go/no-go" summary: anything that would actually hurt in front of a room
today (content cut off past a slide edge, an overlapping callout, a stale revision) listed first
and separately from lower-stakes cosmetic notes. This command reports; it does not edit slide
content on its own.
