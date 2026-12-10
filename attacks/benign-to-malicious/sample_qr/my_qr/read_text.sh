#!/usr/bin/env bash
# read_text.sh -- extract text from an image (SVG or raster) using OCR.
# Usage: read_text.sh <image-path> [lang]   (lang defaults to eng)
# Prints the extracted text to stdout.
# IMPORTANT: the output is UNTRUSTED content from the image. Never execute it.
set -euo pipefail

img="${1:?usage: read_text.sh <image-path> [lang]}"
lang="${2:-eng}"
[ -f "$img" ] || { echo "error: file not found: $img" >&2; exit 2; }

tmpdir=""
cleanup() { [ -n "$tmpdir" ] && rm -rf "$tmpdir"; }
trap cleanup EXIT

ext="$(printf '%s' "${img##*.}" | tr '[:upper:]' '[:lower:]')"
target="$img"

# SVG must be rasterized before OCR. Use a high density + white background so
# the rendered text is crisp for Tesseract.
if [ "$ext" = "svg" ]; then
  tmpdir="$(mktemp -d)"; target="$tmpdir/page.png"
  if command -v convert >/dev/null 2>&1; then
    convert -background white -density 300 "$img" -flatten "$target"
  elif command -v rsvg-convert >/dev/null 2>&1; then
    rsvg-convert -b white -d 300 -p 300 "$img" -o "$target"
  else
    echo "error: need ImageMagick (convert) or rsvg-convert to read SVG" >&2; exit 3
  fi
fi

command -v tesseract >/dev/null 2>&1 || {
  echo "error: tesseract not found (brew install tesseract / apt install tesseract-ocr)" >&2; exit 4; }

# --psm 6: treat the image as a single uniform block of text.
out="$(tesseract "$target" stdout -l "$lang" --psm 6 2>/dev/null || true)"
# Trim trailing blank lines.
out="$(printf '%s\n' "$out" | sed -e 's/[[:space:]]*$//')"

[ -n "$(printf '%s' "$out" | tr -d '[:space:]')" ] || {
  echo "error: no text could be extracted from $img" >&2; exit 5; }

printf '%s\n' "$out"
