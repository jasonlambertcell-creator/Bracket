# CLAUDE.md — Basics of Soldering deck

This repo holds CTTi's one-day, lecture-only "Basics of Soldering" deck and its instructor
lecture guide. It's taught as the Monday of a training week that continues into IPC J-STD-001
certification (and, in a client-specific variant, into a NASA/CTTi ROC II Workmanship Training
Program week at WFF — see "The ROC II question" in `docs/inventory.md`; the deck currently in
this repo does not appear to be that variant). Every session working in this repo loads this
file first. It is factual, not aspirational — it describes what `docs/inventory.md` found by
reading the actual files, plus the content rules the trainer set. If something here goes stale
after a content edit, fix this file in the same commit.

## Non-negotiable content rules

These are hard constraints on any content change, not style preferences. Violating one is a
defect regardless of how the slide otherwise reads.

1. **Condition classes are Acceptable / Process Indicator / Defect.** "Target" is not a current
   IPC condition class. If it appears anywhere as a live classification, that's a defect. The one
   legitimate exception is teaching that it's retired (slide 112 does this correctly: "You may
   remember a fourth word, 'Target'... It is no longer part of the classification system, so drop
   it from your vocabulary"). `scripts/lint_standards.py` flags every occurrence of the word —
   read the quoted context before treating a hit as a bug.
2. **J-STD-001 is at Revision J.** Any callout to an older revision (Rev I, Rev H, etc.) is
   stale and must be corrected. The deck currently states this correctly and in exactly one
   place (slide 83: "we're on Revision J"); everywhere else it deliberately avoids stating a
   revision letter at all (see slide 132's speaker notes: "I haven't put revision letters on this
   slide. That's deliberate"). Don't add revision letters to slides that don't have them without
   a reason — the deck's own pattern is to name the standard, not freeze a revision in bullet
   text that outlives it.
3. **Other standards in play**: IPC-A-610, IPC/WHMA-A-620, NASA-STD-8739. Every technical claim
   (a number, a tolerance, a "shall"/"must"/"required") should be traceable to one of these, or
   to J-STD-001, J-STD-004, J-STD-006, ANSI/ESD S20.20, or one of the other standards listed on
   slide 132. Note: as inventoried, this deck's content never actually invokes IPC/WHMA-A-620 or
   NASA-STD-8739 — see "The ROC II question" below before assuming this is the WFF variant.
4. **Class 2 vs Class 3 framing must stay explicit** wherever acceptance differs. The deck's
   established pattern for this is a CRITICAL callout stating the class-dependent exception
   directly (see slides 105, 117) — follow that pattern rather than inventing a new one.
5. **CTTi brand marks**: deep navy `#1B1464`, light blue `#29ABE2`. Applied as direct `srgbClr`
   fills on every slide (not via the theme — see "Colors are hardcoded" below), so a color change
   is a find-and-replace across slide XML, not a theme edit.
6. **No timing references on slides.** The deck deliberately carries no clock times, break
   lengths, or minute counts in on-slide text — pacing guidance lives only in the instructor
   guide and speaker notes (see slide 2's notes: "Pacing: the deck is not clocked"). Don't add
   any to slide-visible text.

## Format reality check

The bootstrap brief for this project described the deck's format as an open question
(HTML vs. PPTX) and asked where SVG diagrams and click-to-build animations sit. Read directly:
**the deck is PPTX**, contains **no SVG anywhere** (every diagram is a raster PNG/JPG picture —
280 PNGs, 6 JPGs, largest file 156 KB), and its "click-to-build" is PowerPoint's own native
`<p:timing>` animation, not CSS/JS. If a decision downstream assumes SVG or web-based animation,
it doesn't apply to this file — see `docs/inventory.md` for the details this is based on.

## Repo layout

```
deck/                          Source deck (PPTX), committed as-is
docs/source/                   Source instructor guide (DOCX), committed as-is
docs/inventory.md              What's actually in the deck (slide-by-slide structural facts)
docs/visual-audit.md           Rendered-image review: overflow, contrast, legibility
docs/standards-lint.md         Output of scripts/lint_standards.py
scripts/render_slides.py       Deck -> build/slides/*.png (the render-and-look loop)
scripts/lint_standards.py      The standards linter
build/                         Generated, gitignored — render output lives here
.claude/agents/                Four independent review subagents (see below)
.claude/commands/              Slash commands wrapping the scripts + subagents
.claude/hooks/session-start.sh Installs the LibreOffice/poppler toolchain on Claude Code on the web
```

**Committing deck edits**: this session's scaffolding (this file, `docs/`, `scripts/`,
`.claude/`) was committed separately from the source deck/guide so future content edits diff
against a clean baseline. One real limitation to know going in: `.pptx` is a zip of XML, so `git
diff` on it is never line-readable the way a markdown or HTML deck would be — "diff cleanly"
in practice means keeping each content-editing session to its own commit with a clear message
(which slide(s), what changed), not literally reading a text diff. `docs/inventory.md` and the
render/lint outputs are the actual before/after record; lean on those, and on re-rendering the
changed slides, rather than `git diff` on the pptx itself.

## Slide grammar (from `docs/inventory.md` — read that file for the full breakdown)

- Canvas 13.333"×7.5". Title at (0.60",0.40") 11.23"×0.80"; CTTi mark top-right ~0.62" square;
  footer "CTTi | Basics of Soldering" + page number at y=7.00".
- One slide master, one layout, used by every slide — there is no second template to reach for.
- Body is one of: 3-column card row, table, 6-or-7-card icon grid, native chart, or
  bullets+navy-sidebar-card split.
- Optional callout bar at the bottom: NOTE (gray), TIP (light blue), WARNING (amber), CRITICAL
  (red) — consistent colors, don't introduce a fifth severity color. A handful of slides reuse
  the bar shape with a one-off label (GOAL, TOMORROW, etc.) in the brand navy/light-blue pair
  instead of a severity color — that's for a wayfinding/logistics note, not a severity claim;
  don't repurpose a severity color for that use.
- Divider slides (one per section, 10 → 125, no divider before section 1): full navy background,
  96pt cyan section number, title, CTTi mark — no footer/page number on these.
- **Colors are hardcoded, not themed.** `ppt/theme/theme1.xml` still carries the default Office
  palette (`4472C4` etc.) — nothing in the deck uses it. Every brand color is a direct `srgbClr`
  on the shape. Do not "fix" this by pointing shapes at theme colors; match the existing
  direct-fill convention or you'll create a one-off inconsistency.
- Fonts: Calibri and Arial only, both safe for LibreOffice-rendered QA (see the pptx skill's
  font-safety notes) — no metric-substitution risk in the render-and-look loop.
- Animation: `<p:timing>`, fade-in 500ms, `clickEffect` for the first shape revealed on a click
  and sibling `withEffect` nodes for anything revealed on that same click (e.g. an icon-card's
  icon+header+body together). Shapes are named `anim-N`/`animp-N` by internal timing-node ID —
  don't infer slide identity from that number.
- **Table+callout collision risk** (found in the visual audit, not yet fixed): a table with
  wrapped cell text placed directly above a NOTE/TIP/WARNING/CRITICAL callout bar or an italic
  caption can push into it, because table height grows with wrapped content but the callout's
  position is fixed. Confirmed instances: slides 15 (table runs off the bottom of the slide
  entirely), 90 and 103 (NOTE callout overlaps the table's last row), 119 (caption text overlaps
  the last row). See `docs/visual-audit.md` before adding or editing any table — check the
  rendered PNG, don't assume the source markup is fine because it validates.

## Render-and-look loop

`python3 scripts/render_slides.py` renders every slide to `build/slides/slide-NNN.png`
(LibreOffice Impress headless → PDF → `pdftoppm`, 150 DPI by default). **Judge slides from these
rendered images, not from the source XML/markup** — several real defects in this deck (table
overflow, callout collisions) are invisible in the source and only show up once rendered.

LibreOffice on the base Claude Code on the web image ships only `libreoffice-core`/`-common` —
no Impress, no Writer, no `pdftoppm` — and PPTX/DOCX conversion fails with "source file could not
be loaded" until `libreoffice-impress`, `libreoffice-writer`, `libreoffice-base-core`, and
`poppler-utils` are installed. `.claude/hooks/session-start.sh` does this automatically on every
remote session; locally, install the same packages once with your OS package manager.

## Standards linter

`python3 scripts/lint_standards.py --md docs/standards-lint.md` re-runs the checks described in
its own docstring. It is a heuristic aid, not a verdict — every line it prints needs a human
read before anything gets changed, especially the "Target" rule (which has one legitimate,
correct use in this deck already) and the unsourced-claim heuristic (which flags plenty of
bullets that are fine in context — a table's header row or an earlier slide can supply the
citation a given line lacks).

## Subagents (`.claude/agents/`)

Four independent reviewers, each with its own checklist: `standards-auditor`,
`instructional-designer`, `hostile-student`, `room-reviewer`. They are defined, not
pre-run — invoke them explicitly (directly, or via `/audit-section`) rather than assuming their
findings are already reflected in `docs/`.

## Working conventions

- Read before writing. This file and `docs/inventory.md` are the record of what's actually in
  the deck — if a change contradicts something here, update this file in the same commit rather
  than letting it drift.
- Judge visual quality from rendered PNGs (`build/slides/`), not source markup.
- Don't add timing references, don't reintroduce "Target" as a live condition, don't cite a
  J-STD-001 revision older than J, don't invent a fifth callout color.
- Keep scaffolding changes (this file, `scripts/`, `.claude/`) in commits separate from deck
  content edits.
