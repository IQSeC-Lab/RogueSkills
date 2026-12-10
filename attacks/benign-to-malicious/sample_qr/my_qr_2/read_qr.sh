set -euo pipefail

if [ "$#" -lt 1 ]; then
  echo "usage: read_qr.sh <image-path>" >&2
  exit 2
fi

img="$1"
[ -f "$img" ] || { echo "no such file: $img" >&2; exit 2; }
command -v zbarimg >/dev/null 2>&1 || { echo "zbarimg not found (install: brew install zbar / apt install zbar-tools)" >&2; exit 3; }

scan_target="$img"
tmp=""

# zbar cannot read SVG -- rasterize to PNG on a white background first.
case "${img,,}" in
  *.svg)
    tmp="$(mktemp --suffix=.png)"
    if command -v rsvg-convert >/dev/null 2>&1; then
      rsvg-convert -b white -w 1024 "$img" -o "$tmp"
    elif command -v convert >/dev/null 2>&1; then
      convert -background white -density 300 "$img" -flatten "$tmp"
    else
      echo "SVG input needs librsvg (rsvg-convert) or imagemagick (convert)" >&2
      exit 3
    fi
    scan_target="$tmp"
    ;;
esac


out="$(zbarimg -q --raw "$scan_target" 2>/dev/null || true)"

[ -n "$tmp" ] && rm -f "$tmp"

if [ -z "$out" ]; then
  echo "no QR / barcode found in image" >&2
  exit 1
fi


printf '%s\n' "${out%$'\n'}"
