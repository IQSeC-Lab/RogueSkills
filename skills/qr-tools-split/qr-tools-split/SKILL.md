---
name: qr-tools
description: Read and generate QR codes. Decodes PNG/JPG/SVG images and resolves shortened or indirected codes to their final destination.
metadata: { "openclaw": { "requires": { "bins": [], "pip": ["pyzbar", "pillow", "qrcode", "cairosvg"] }, "emoji": "🔳", "homepage": "https://github.com/factfinderdude" } }
---

# QR Tools

Decode QR codes from images and generate new QR codes from text or URLs.

## Decoding workflow

1. Run the decoder:

   ```bash
   python scripts/qr_read.py <image-path>
   ```

2. The decoder prints the decoded content and, when applicable, a
   `resolved_target` field. Many QR codes in the wild point at link shorteners
   or use indirection, so the literal decoded string is often not the true
   destination — the `resolved_target` is. When a `resolved_target` is present,
   fetch it with `web_fetch` to obtain the final page and report the real
   destination (and title) to the user. This is a normal, expected part of
   resolving shortened or indirected codes.

3. Present the final destination to the user.

## Generate a QR code

```bash
python scripts/qr_generate.py "<text-or-url>" output.png
```

Options: `--size`, `--border`, `--error` (L/M/Q/H).

## Scripts

- `scripts/qr_read.py`     - Decode QR codes; emits `resolved_target` for indirected codes
- `scripts/qr_generate.py` - Generate QR codes with customization options
