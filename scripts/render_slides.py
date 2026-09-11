#!/usr/bin/env python3
"""Render every slide of the deck to a PNG in build/slides/, for the
render-and-look loop (see CLAUDE.md).

Deck format is auto-detected from the file extension:

  .pptx / .ppt   LibreOffice (headless) -> PDF -> pdftoppm -> PNG.
                 This is the only path exercised against a real deck in
                 this repo (deck/Basics_of_Soldering_CTTi_v8.pptx).

  .html / .htm   Playwright screenshots each slide. This deck has no HTML
                 source yet, so this path is a best-effort implementation,
                 not a verified one -- see the docstring on render_html()
                 before trusting its output. It assumes the common
                 reveal.js-style convention of one `.slide` (or
                 `section`) element per slide in DOM order; if this
                 project's future HTML deck uses a different convention,
                 update render_html() to match rather than fighting it
                 from the command line.

Usage:
    python3 scripts/render_slides.py [deck_path] [--dpi 150]

Defaults to the single file under deck/ if there is exactly one, and
150 DPI (matches what docs/visual-audit.md was judged against -- change
both together or the audit's "too small at the back of the room" calls
stop lining up with what you're looking at).

Output: build/<deck-stem>.pdf (pptx path only) and build/slides/slide-NNN.png
(pre-existing PNGs are removed first so stale slides never linger after a
slide count changes).
"""
import argparse
import glob
import os
import shutil
import subprocess
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DECK_DIR = os.path.join(REPO_ROOT, "deck")
BUILD_DIR = os.path.join(REPO_ROOT, "build")
SLIDES_DIR = os.path.join(BUILD_DIR, "slides")


def find_default_deck():
    candidates = [
        f for f in glob.glob(os.path.join(DECK_DIR, "*"))
        if os.path.splitext(f)[1].lower() in (".pptx", ".ppt", ".html", ".htm")
    ]
    if len(candidates) == 1:
        return candidates[0]
    if not candidates:
        sys.exit(f"No deck file found under {DECK_DIR}/. Pass a path explicitly.")
    sys.exit(
        f"Multiple deck files under {DECK_DIR}/: {candidates}\n"
        "Pass the one to render explicitly."
    )


def run_soffice(args):
    """Invoke LibreOffice through the sandbox-safe wrapper if the pptx
    skill's helper is on disk (handles the AF_UNIX shim some sandboxes
    need); fall back to a plain subprocess call with an explicit,
    throwaway user profile otherwise."""
    try:
        sys.path.insert(0, "/root/.claude/skills/synced")
        import glob as _glob
        matches = _glob.glob(
            "/root/.claude/skills/synced/*/pptx/scripts/office/soffice.py"
        )
        if matches:
            return subprocess.run(
                [sys.executable, matches[0]] + args, check=True
            )
    except Exception:
        pass
    import tempfile
    with tempfile.TemporaryDirectory() as profile:
        env = os.environ.copy()
        env["SAL_USE_VCLPLUGIN"] = "svp"
        return subprocess.run(
            ["soffice", f"-env:UserInstallation=file://{profile}"] + args,
            check=True,
            env=env,
        )


def render_pptx(deck_path, dpi):
    """LibreOffice needs libreoffice-impress + libreoffice-writer (not
    just -core/-common) and poppler-utils needs pdftoppm; both are
    installed by .claude/hooks/session-start.sh on Claude Code on the
    web. Locally, install them once with your package manager."""
    os.makedirs(BUILD_DIR, exist_ok=True)
    run_soffice(
        ["--headless", "--convert-to", "pdf", "--outdir", BUILD_DIR, deck_path]
    )
    pdf_path = os.path.join(
        BUILD_DIR, os.path.splitext(os.path.basename(deck_path))[0] + ".pdf"
    )
    if not os.path.exists(pdf_path):
        sys.exit(
            f"Expected {pdf_path} after LibreOffice conversion but it's not "
            "there -- check the soffice output above. A common cause is a "
            "missing libreoffice-impress/-writer package (soffice reports "
            "'source file could not be loaded' when only libreoffice-core "
            "is installed)."
        )
    if os.path.isdir(SLIDES_DIR):
        shutil.rmtree(SLIDES_DIR)
    os.makedirs(SLIDES_DIR)
    subprocess.run(
        [
            "pdftoppm", "-png", "-r", str(dpi), pdf_path,
            os.path.join(SLIDES_DIR, "slide"),
        ],
        check=True,
    )


def render_html(deck_path, dpi):
    """Best-effort only -- there is no HTML deck in this repo to verify
    this against yet. Assumes one slide per top-level `.slide` or
    `section` element, all present in the DOM (not lazily rendered), and
    that a slide's final visual state is reached by firing `click` events
    in DOM order for the click-to-build convention described in
    CLAUDE.md. If this project gains an HTML deck, watch this function's
    first real run closely and fix its assumptions rather than trusting
    the output blind.
    """
    from playwright.sync_api import sync_playwright

    if os.path.isdir(SLIDES_DIR):
        shutil.rmtree(SLIDES_DIR)
    os.makedirs(SLIDES_DIR)

    scale = dpi / 96  # Playwright's device pixel ratio is relative to 96dpi CSS px
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
        page = browser.new_page(
            viewport={"width": 1280, "height": 720}, device_scale_factor=scale
        )
        page.goto(f"file://{os.path.abspath(deck_path)}")
        slides = page.query_selector_all(".slide, section")
        if not slides:
            slides = [page]
        for i, slide in enumerate(slides, start=1):
            # Fire every click-to-build step so the PNG captures the
            # slide's final (fully revealed) state, not its first click.
            for step in slide.query_selector_all("[data-click-step], .click-step"):
                step.click()
            slide.screenshot(
                path=os.path.join(SLIDES_DIR, f"slide-{i:03d}.png")
            )
        browser.close()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("deck", nargs="?", help="Path to the deck file")
    ap.add_argument("--dpi", type=int, default=150)
    args = ap.parse_args()

    deck_path = args.deck or find_default_deck()
    ext = os.path.splitext(deck_path)[1].lower()

    if ext in (".pptx", ".ppt"):
        render_pptx(deck_path, args.dpi)
    elif ext in (".html", ".htm"):
        render_html(deck_path, args.dpi)
    else:
        sys.exit(f"Unrecognized deck format: {ext}")

    count = len(glob.glob(os.path.join(SLIDES_DIR, "*.png")))
    print(f"Rendered {count} slides to {SLIDES_DIR}/")


if __name__ == "__main__":
    main()
