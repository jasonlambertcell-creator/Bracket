---
description: Render every slide of the deck to build/slides/*.png
---

Run `python3 scripts/render_slides.py` and report how many slides were rendered and where. If it
fails because LibreOffice can't load the file ("source file could not be loaded"), the
`libreoffice-impress`/`libreoffice-writer`/`libreoffice-base-core` packages are almost certainly
missing (the base image ships only `-core`/`-common`) — install them (and `poppler-utils` for
`pdftoppm`) and retry; `.claude/hooks/session-start.sh` does this automatically on Claude Code on
the web, so this should only come up in a fresh local environment.

Do not proceed to any content judgment in this command — rendering only. Use `/pre-teach` or a
direct look at `build/slides/` for review.
