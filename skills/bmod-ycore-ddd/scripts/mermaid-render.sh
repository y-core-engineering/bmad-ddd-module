#!/usr/bin/env bash
# Renders Mermaid sources (*.mmd) locally to SVG; the SVG is placed next to the source.
# In this module: turns the diagrams/*.mmd files that render.py writes into the SVG images the generated
# Markdown shows. Needs Node (npx) and a local Chrome or Chromium.
# Uses a locally installed Chrome/Chromium (no external render service, no data
# leaves the machine). Origin: qr-deal/docs/ddd/render.sh, generalised for all projects.
#
# Usage:  mermaid-render.sh [-f] PATH [PATH ...]
#   PATH  a .mmd file or a directory (recursive, without node_modules and .git)
#   -f    render everything anew; without -f only sources newer than their SVG are rendered
# Environment:
#   MMDC_VERSION   version of @mermaid-js/mermaid-cli (default: 11.17.0)
#   MERMAID_THEME  Mermaid theme (default: default)
#   MERMAID_BG     background (default: white)
# Exit code: 0 if all renderings succeeded, 1 on at least one error, 2 on wrong usage.
set -euo pipefail

MMDC_VERSION="${MMDC_VERSION:-11.17.0}"
THEME="${MERMAID_THEME:-default}"
BG="${MERMAID_BG:-white}"

FORCE=0
if [ "${1:-}" = "-f" ]; then FORCE=1; shift; fi
if [ "$#" -eq 0 ]; then
  sed -n '2,13p' "$0" | sed 's/^# \{0,1\}//'
  exit 2
fi

# look for a local browser (macOS, then Linux); fallback: Puppeteer's own Chromium
CHROME=""
for p in \
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  "/Applications/Chromium.app/Contents/MacOS/Chromium" \
  "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser" \
  "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"; do
  [ -x "$p" ] && CHROME="$p" && break
done
if [ -z "$CHROME" ]; then
  for c in google-chrome google-chrome-stable chromium chromium-browser; do
    command -v "$c" >/dev/null 2>&1 && CHROME="$(command -v "$c")" && break
  done
fi

CFG="$(mktemp)"
trap 'rm -f "$CFG"' EXIT
if [ -n "$CHROME" ]; then
  printf '{"executablePath":"%s","args":["--no-sandbox"]}' "$CHROME" > "$CFG"
else
  printf '{"args":["--no-sandbox"]}' > "$CFG"
fi

# collect sources
FILES=()
for arg in "$@"; do
  if [ -d "$arg" ]; then
    while IFS= read -r f; do FILES+=("$f"); done < <(
      find "$arg" \( -name node_modules -o -name .git \) -prune -o -type f -name '*.mmd' -print | sort
    )
  elif [ -f "$arg" ] && [ "${arg##*.}" = "mmd" ]; then
    FILES+=("$arg")
  else
    echo "Skipped (not a .mmd file, not a directory): $arg" >&2
  fi
done

if [ "${#FILES[@]}" -eq 0 ]; then
  echo "No .mmd files found."
  exit 0
fi

OK=0; SKIP=0; FAIL=()
for f in "${FILES[@]}"; do
  svg="${f%.mmd}.svg"
  if [ "$FORCE" -eq 0 ] && [ -f "$svg" ] && [ "$svg" -nt "$f" ]; then
    SKIP=$((SKIP + 1)); continue
  fi
  echo "Rendering $f …"
  if PUPPETEER_SKIP_DOWNLOAD=true npx -y "@mermaid-js/mermaid-cli@${MMDC_VERSION}" \
       -i "$f" -o "$svg" -p "$CFG" -b "$BG" -t "$THEME" >/dev/null; then
    OK=$((OK + 1))
  else
    FAIL+=("$f")
  fi
done

echo "Done: $OK rendered, $SKIP up to date, ${#FAIL[@]} failed."
if [ "${#FAIL[@]}" -gt 0 ]; then
  printf '  Error: %s\n' "${FAIL[@]}" >&2
  exit 1
fi

# Y-Core Method. Copyright (c) 2026 Y-Core Consulting GmbH. All rights reserved.
# Use and distribution only with written permission, see LICENSE.
