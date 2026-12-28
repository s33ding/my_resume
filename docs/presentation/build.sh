#!/usr/bin/env bash
# Build the presentation PDF by printing slides.html with headless Chromium.
# Needs chromium-browser. Fonts come from site/media/fonts, icons from img/aws.
# Output: portfolio.pdf (1920x1080 pages). Run: bash docs/presentation/build.sh
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
CHROME="${CHROME:-$(command -v chromium-browser || command -v chromium || command -v google-chrome)}"
"$CHROME" --headless=new --no-sandbox --disable-gpu --no-pdf-header-footer \
  --virtual-time-budget=5000 --print-to-pdf=portfolio.pdf "file://$PWD/slides.html" 2>/dev/null
echo "wrote $PWD/portfolio.pdf"
