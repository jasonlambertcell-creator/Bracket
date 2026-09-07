# Visual audit

Judged from the rendered PNGs in `build/slides/` (150 DPI, `python3 scripts/render_slides.py`),
not from the source XML — every finding below was confirmed by looking at the actual image.
Coverage: all 134 slides reviewed at thumbnail-grid scale (via the pptx skill's `thumbnail.py`);
~40 slides pulled at full 2001×1125 resolution for close inspection, prioritized by table row
count, wrapped-cell content, and anything that looked crowded or tight at thumbnail scale.

## Ranked by teach impact

### 1. Content cut off past the slide's bottom edge — Slide 15

**"Laminate Materials and Why Tg Matters."** The table's 7th row ("Moisture absorption") is
rendered **entirely below the visible slide** — its "What It Means" and "Why the Solderer Cares"
text is fully invisible in the rendered output, not just crowded. There's no footer or page
number visible on this render either; the table has pushed everything below it off-slide. This
is the single worst defect found: a trainer running this deck as-is loses the last row of content
with no visual sign anything is missing (the table's border looks like it simply ends).

### 2. Bullet list overflow, text cut off at the bottom — Slides 130, 132

Both are in the closing section (10) and both lose text off the bottom edge:

- **Slide 130 ("What to Expect in J-STD-001 This Week")**: the last bullet ("Ask questions
  early — the first day of 001 builds on everything we did today") is rendered overlapping the
  footer text, with "everything we did today" clipped off entirely below the slide boundary.
- **Slide 132 ("Standards Referenced in This Course")**: the second-to-last bullet
  (IPC-TM-650) collides with the footer/page-number line, and the last two bullets in the source
  content (RoHS Directive, WEEE Directive — confirmed present in the extracted text) are **not
  visible in the render at all**. This is the standards summary slide the guide's speaker notes
  call "in your handout" — as rendered, two of the ten standards listed are invisible.

Both slides use the same layout (bulleted list left, navy sidebar card right) and both have
7–10 bullets; slides using the same layout with fewer bullets (e.g. slide 7, 7 bullets) fit fine.
This reads as a fixed text-box height that wasn't rechecked against final bullet count/length —
worth checking every slide on this layout, not just these two, before teaching.

### 3. Table height collides with a callout or caption below it — Slides 90, 103, 119 (confirmed); 26, 62 (tight, borderline)

A systemic pattern, not a one-off: a table's row height grows with wrapped cell text, but a
NOTE/TIP/WARNING/CRITICAL callout bar or italic caption placed under it sits at a fixed position.
When the table runs long enough, the two collide.

- **Slide 90 ("Heat Source Comparison")**: the NOTE callout's label and top line of body text
  are overlapped by the table's last row ("Induction heater") — both are legible only because the
  overlap is partial, but "NOTE" itself is obscured.
- **Slide 103 ("Cleanliness Testing")**: same pattern — the NOTE box overlaps "Visual
  inspection," the table's last row.
- **Slide 119 ("Chip Component Acceptance Criteria by Class")**: the italic caption below the
  table ("Percentages are of the pad width...") is fully overlapped by and interleaved with the
  table's last row ("Minimum solder thickness") — both are rendered on top of each other and
  neither is cleanly readable in that band. This is the clearest case of the two elements
  actually crossing through each other rather than just sitting close.
- **Slide 26 and 62**: the caption directly beneath the table touches the table's bottom border
  with no visible gap — not yet overlapping, but zero margin for error on any future edit that
  adds a line of wrap to any cell.
- **Slide 113 ("Common Solder Defects", 11 rows, no callout)**: the footer line is faint/tight
  against the table's last row border — a near miss, not a clear overlap, but confirms that
  tables alone (no callout) can also run right up to the footer once they're long enough.

Contrast with what *doesn't* break: slides 82, 95, 113, 117, 127, 128 have equal or higher row
counts (7–11 rows) but either have shorter cell text (less wrapping) or no callout beneath them,
and render cleanly with comfortable margin. **The risk factor is total wrapped-line count in the
table, not row count by itself** — a 6-row table with long cells (15, which broke completely) is
riskier than an 11-row table with short cells (113, which nearly didn't).

**Recommendation for any future content pass**: treat "table + callout/caption below it" as a
combination that needs a rendered-image check every time either one changes, not just at
authoring time — the failure is invisible in the source markup and only shows up rendered.

### 4. Smallest text in the deck is also the densest

Font sizes actually used (see `docs/inventory.md`): 14pt dominates body bullets, but **10pt is
the second most common size** (500 runs) and is concentrated in table cells — the same tables
flagged above for overflow risk. A 10pt table cell is roughly 30% smaller than the deck's
standard 14pt bullet; on tables that are already dense with technical figures (e.g. slide 103's
cleanliness-testing thresholds, slide 113's defect gallery), this is the material most likely to
be unreadable from the back of a training room, and it's also the material most likely to carry
a number a student needs to get right. This isn't a rendering defect — the deck looks internally
consistent and deliberately designed — but it's worth a physical-room check (stand at the back
row with the actual projector before teaching) rather than assuming the pattern that works for
14pt bullets also works for 10pt table cells.

### 5. Everything else checked — no defects found

The following were specifically checked at full resolution and are clean: contrast (no
light-on-light or dark-on-dark text anywhere sampled — the navy/white and callout color pairs
all read clearly), icon-grid slides (6- and 7-card layouts: slides 8, 17, 28, 47, 73, 76, 84, 86,
89, 108, 109, 122, 126, 131, 133 — generous margins, consistent icon-circle treatment, no
crowding), diagram slides with native drawings (e.g. slide 44 "A Compliant Workstation" — plenty
of whitespace, arguably under-filled but never cramped), divider slides (all ten render
identically and cleanly), title/footer placement (consistent across every slide checked; no
inconsistent margins found).

## Method note

Coverage was prioritized by risk (table row count, wrapped-cell density, anything visibly tight
at thumbnail scale) rather than exhaustive per-slide review at full resolution. The four
confirmed table/callout collisions and the two bullet-overflow slides establish a clear pattern;
a full per-slide pass (or the `room-reviewer` subagent, `.claude/agents/room-reviewer.md`) is the
next step before this deck is taught as-is, specifically to check every slide sharing a layout
with 15/90/103/119/130/132 for the same failure mode.
