#!/bin/bash
# Installs the toolchain the render-and-look loop and linter depend on:
#   - LibreOffice Impress/Writer (headless PPTX/DOCX -> PDF for the render pipeline)
#   - poppler-utils (pdftoppm, PDF -> PNG)
#   - Python: python-pptx, Pillow, markitdown, defusedxml, lxml, playwright (HTML decks)
# Only runs in Claude Code on the web (remote) sessions -- a local dev machine
# is expected to already have these, or the user installs them once themselves.
set -euo pipefail

if [ "${CLAUDE_CODE_REMOTE:-}" != "true" ]; then
  exit 0
fi

# --- LibreOffice Impress/Writer + poppler-utils ---
# The base image ships libreoffice-core/-common only (no Impress/Writer
# component, so PPTX/DOCX -> PDF conversion fails with "source file could
# not be loaded"), and no pdftoppm. Install the missing pieces.
need_apt=0
dpkg -s libreoffice-impress  >/dev/null 2>&1 || need_apt=1
dpkg -s libreoffice-writer   >/dev/null 2>&1 || need_apt=1
dpkg -s libreoffice-base-core >/dev/null 2>&1 || need_apt=1
dpkg -s poppler-utils        >/dev/null 2>&1 || need_apt=1

if [ "$need_apt" = "1" ]; then
  apt-get update -qq
  apt-get install -y --no-install-recommends \
    libreoffice-impress libreoffice-writer libreoffice-base-core poppler-utils
fi

# --- Python packages ---
python3 -c "import pptx, PIL, markitdown, defusedxml, lxml" >/dev/null 2>&1 \
  || pip install --quiet "markitdown[pptx,docx]" python-pptx Pillow defusedxml lxml

# Playwright's browser binary is pre-provisioned at /opt/pw-browsers with
# PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 already set -- installing the python
# package here will not trigger a re-download.
python3 -c "import playwright" >/dev/null 2>&1 || pip install --quiet playwright
