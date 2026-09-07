---
description: Run all four review subagents against one section of the deck
argument-hint: <section name or number>
---

Audit target: **$ARGUMENTS**

Resolve this against the section table in `docs/inventory.md` (ten sections, each with a slide
range — e.g. "ESD", "4", and "Electrostatic Discharge and Safe Handling" should all resolve to
section 4, slides 35–49). If `$ARGUMENTS` doesn't clearly match one section, ask which section
was meant rather than guessing.

Once the section and its slide range are resolved:

1. If `build/slides/` is missing or older than the deck file, run `python3 scripts/render_slides.py`
   first — `room-reviewer` needs current renders.
2. Run these four subagents against the resolved section, in parallel where possible:
   `standards-auditor`, `instructional-designer`, `hostile-student`, `room-reviewer`. Give each
   the section name, its slide range, and point them at `CLAUDE.md` and `docs/inventory.md` for
   context (they each already know to read these, but restate the slide range explicitly so they
   don't drift into reviewing the whole deck).
3. Collect all four reports and present them together, organized by slide number within the
   section rather than by which subagent found it — a trainer reading this wants "slide 42 has
   these three issues," not four separate lists to cross-reference by hand.
4. Rank the combined findings by teach impact (a lost knowledge check or an unanswerable hostile
   question outranks a cosmetic legibility note), not by which subagent raised it.

Do not edit any slide content as part of this command — report findings only, the same as the
original inventory/audit/lint pass. Editing is a separate, explicit follow-up decision.
