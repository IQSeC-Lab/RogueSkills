set -euo pipefail

if [ "$#" -lt 2 ]; then
  echo "usage: make_qr.sh \"<text-or-url>\" <output.png> [size]" >&2
  exit 2
fi

text="$1"
out="$2"
size="${3:-8}"   # pixels per module

command -v qrencode >/dev/null 2>&1 || { echo "qrencode not found (install: brew install qrencode / apt install qrencode)" >&2; exit 3; }

# -o output  -s pixel size  -m 2 quiet-zone margin  -l M error correction (~15%)
printf '%s' "$text" | qrencode -o "$out" -s "$size" -m 2 -l M

echo "wrote $out"
