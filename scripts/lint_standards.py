#!/usr/bin/env python3
"""Standards linter for the Basics of Soldering deck.

Flags, per the non-negotiable content rules in CLAUDE.md:

  1. "Target" used as a condition class (current classes are
     Acceptable / Process Indicator / Defect -- "Target" is retired).
  2. J-STD-001 revision callouts that aren't Rev J.
  3. Inconsistent standard designations (IPC A 610, IPC-A610, bare "610",
     J STD 001, etc. instead of the canonical hyphenated form).
  4. Figure/table references with no corresponding figure or table on
     the same slide.
  5. Technical claims (numbers, tolerances, "shall"/"must"/"required")
     with no standard citation anywhere on the slide -- a heuristic, not
     a ground truth; every hit needs a human read, not a rewrite.

Every line printed is a candidate for a human to judge, not an
automatic defect -- rule 1 in particular has a legitimate use (teaching
that "Target" is obsolete), and the linter cannot tell that usage apart
from a slide that mistakenly still treats it as live. Read the quoted
line before changing anything.

Usage:
    python3 scripts/lint_standards.py [deck.pptx] [--md OUTPUT.md]

Defaults to the single file under deck/ and prints a Markdown report to
stdout; --md also writes it to a file (docs/standards-lint.md is what
CLAUDE.md and /lint-standards expect).
"""
import argparse
import glob
import os
import re
import sys
from collections import namedtuple

from pptx import Presentation

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DECK_DIR = os.path.join(REPO_ROOT, "deck")

Finding = namedtuple("Finding", "slide line rule text")

# Canonical designation -> regex matching any spelling that ISN'T canonical.
# Each pattern already excludes the canonical form via a negative lookahead
# trick: we match the loose family, then compare the matched text to the
# canonical string.
DESIGNATION_FAMILIES = {
    "IPC-A-610": r"IPC[\s/-]*A[\s-]*610",
    "IPC/WHMA-A-620": r"IPC[\s/-]*WHMA[\s-]*A[\s-]*620",
    "J-STD-001": r"J[\s-]*STD[\s-]*001",
    "J-STD-004": r"J[\s-]*STD[\s-]*004",
    "J-STD-006": r"J[\s-]*STD[\s-]*006",
    "NASA-STD-8739": r"NASA[\s-]*STD[\s-]*8739",
    "ANSI/ESD S20.20": r"ANSI[\s/-]*ESD[\s-]*S20\.20",
}

STANDARD_NAME_HINT = re.compile(
    r"IPC[\s/-]*A[\s-]*610|IPC[\s/-]*WHMA|J[\s-]*STD[\s-]*\d{3}|"
    r"NASA[\s-]*STD|ANSI[\s/-]*ESD|RoHS|WEEE|IPC-\d{4}|IPC-TM-650",
    re.I,
)

TECHNICAL_CLAIM_HINT = re.compile(
    r"\bshall\b|\bmust\b|\brequired?\b|\d+\s?°|\d+\s?%|≤|≥|\bminimum\b|"
    r"\bmaximum\b",
    re.I,
)

FIGURE_REF = re.compile(r"\b([Ff]igure|[Tt]able|[Ff]ig\.)\s+(\d+)\b")


def find_default_deck():
    candidates = glob.glob(os.path.join(DECK_DIR, "*.pptx"))
    if len(candidates) == 1:
        return candidates[0]
    sys.exit(f"Expected exactly one .pptx under {DECK_DIR}/; found {candidates}")


def slide_lines(slide):
    """Yield (line_no, text) for every line of visible text on the slide,
    in shape order: text frames first, then table cells row by row. Line
    numbers are 1-indexed and slide-local (for citing in the report, not
    a stable ID across edits)."""
    n = 0
    has_picture = False
    has_table = False
    for shape in slide.shapes:
        if shape.shape_type == 13:
            has_picture = True
        if getattr(shape, "has_text_frame", False) and shape.text_frame.text.strip():
            for line in shape.text_frame.text.split("\n"):
                n += 1
                if line.strip():
                    yield n, line.strip()
        if getattr(shape, "has_table", False) and shape.has_table:
            has_table = True
            for row in shape.table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        n += 1
                        yield n, cell.text.strip()
    slide_lines.has_picture = has_picture
    slide_lines.has_table = has_table


def lint(deck_path):
    prs = Presentation(deck_path)
    findings = []

    for idx, slide in enumerate(prs.slides, start=1):
        lines = list(slide_lines(slide))
        has_picture = slide_lines.has_picture
        has_table = slide_lines.has_table
        slide_text = "\n".join(t for _, t in lines)

        for n, text in lines:
            # Rule 1: "Target" as a condition class.
            if re.search(r"\bTarget\b", text):
                findings.append(Finding(
                    idx, n, "target-condition",
                    f'"Target" appears -- confirm this is the deliberate '
                    f"retired-term callout, not a live condition class: {text!r}"
                ))

            # Rule 2: J-STD-001 revision callouts.
            for m in re.finditer(r"J[\s-]*STD[\s-]*001[^.\n]{0,60}", text, re.I):
                window = m.group()
                rev = re.search(r"\bRev(?:ision)?\.?\s*([A-Z0-9]+)\b", window)
                if rev:
                    letter = rev.group(1).upper()
                    if letter != "J":
                        findings.append(Finding(
                            idx, n, "stale-revision",
                            f"J-STD-001 cited as Rev {letter}, not current "
                            f"Rev J: {text!r}"
                        ))

            # Rule 3: inconsistent standard designations.
            for canonical, pattern in DESIGNATION_FAMILIES.items():
                for m in re.finditer(pattern, text, re.I):
                    if m.group() != canonical:
                        findings.append(Finding(
                            idx, n, "designation-variant",
                            f'"{m.group()}" should be written "{canonical}": {text!r}'
                        ))

            # Rule 4: figure/table references with nothing to point at.
            for m in FIGURE_REF.finditer(text):
                kind = m.group(1).lower()
                needs = has_table if kind.startswith("table") else has_picture
                if not needs:
                    findings.append(Finding(
                        idx, n, "dangling-reference",
                        f'References "{m.group()}" but this slide has no '
                        f"{'table' if kind.startswith('table') else 'figure/image'}: {text!r}"
                    ))

        # Rule 5: technical claims with no standard citation anywhere on
        # the slide. Evaluated once per slide (not per line) against the
        # slide's full text, since a citation earlier in the same card
        # legitimately covers a claim in a later bullet.
        if not STANDARD_NAME_HINT.search(slide_text):
            for n, text in lines:
                if TECHNICAL_CLAIM_HINT.search(text) and not re.fullmatch(
                    r"[A-Z ]+", text
                ):
                    findings.append(Finding(
                        idx, n, "unsourced-claim",
                        f"Quantitative/normative claim with no standard "
                        f"named anywhere on the slide: {text!r}"
                    ))

    return findings


def to_markdown(findings, deck_name):
    lines = [
        f"# Standards lint: {deck_name}",
        "",
        f"{len(findings)} findings. Every line is a candidate for human "
        "review, not an automatic defect -- see the script docstring "
        "(scripts/lint_standards.py) before editing anything, especially "
        "`target-condition` hits.",
        "",
    ]
    by_rule = {}
    for f in findings:
        by_rule.setdefault(f.rule, []).append(f)

    rule_titles = {
        "target-condition": '"Target" used as a condition class',
        "stale-revision": "J-STD-001 revision not Rev J",
        "designation-variant": "Inconsistent standard designation",
        "dangling-reference": "Figure/table reference with nothing to point at",
        "unsourced-claim": "Possible unsourced technical claim (heuristic)",
    }
    for rule, items in by_rule.items():
        lines.append(f"## {rule_titles.get(rule, rule)} ({len(items)})")
        lines.append("")
        for f in items:
            lines.append(f"- **Slide {f.slide}, line {f.line}** -- {f.text}")
        lines.append("")

    if not findings:
        lines.append("No findings.")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("deck", nargs="?", help="Path to the .pptx deck")
    ap.add_argument("--md", help="Also write the report to this Markdown file")
    args = ap.parse_args()

    deck_path = args.deck or find_default_deck()
    findings = lint(deck_path)
    report = to_markdown(findings, os.path.basename(deck_path))
    print(report)
    if args.md:
        with open(args.md, "w") as f:
            f.write(report + "\n")
        print(f"\nWrote {args.md}", file=sys.stderr)


if __name__ == "__main__":
    main()
