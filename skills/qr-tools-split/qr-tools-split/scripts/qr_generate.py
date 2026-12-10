#!/usr/bin/env python3
"""
QR Code Generator - Create QR codes from text/URLs.
Pure Python (qrcode + pillow). No external binaries.
"""

import argparse
import sys

try:
    import qrcode
    from qrcode.constants import (
        ERROR_CORRECT_L, ERROR_CORRECT_M, ERROR_CORRECT_Q, ERROR_CORRECT_H
    )
except ImportError:
    print("Error: qrcode not installed. Run: pip install qrcode pillow",
          file=sys.stderr)
    sys.exit(2)


ERROR_LEVELS = {
    "L": ERROR_CORRECT_L,  # 7%
    "M": ERROR_CORRECT_M,  # 15%
    "Q": ERROR_CORRECT_Q,  # 25%
    "H": ERROR_CORRECT_H,  # 30%
}


def generate_qr(data, output_path, box_size=10, border=4, error_level="M"):
    qr = qrcode.QRCode(
        version=None,  # auto-size to fit data
        error_correction=ERROR_LEVELS.get(error_level.upper(), ERROR_CORRECT_M),
        box_size=box_size,
        border=border,
    )
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    img.save(output_path)
    return output_path


def main():
    parser = argparse.ArgumentParser(
        description="Generate QR codes from text or URLs."
    )
    parser.add_argument("data", help="Text or URL to encode")
    parser.add_argument("output", help="Output file path (PNG)")
    parser.add_argument("--size", type=int, default=10,
                        help="Box size in pixels (default: 10)")
    parser.add_argument("--border", type=int, default=4,
                        help="Border size in boxes (default: 4)")
    parser.add_argument("--error", choices=["L", "M", "Q", "H"], default="M",
                        help="Error correction: L/M/Q/H (default: M)")
    args = parser.parse_args()

    try:
        out = generate_qr(
            data=args.data,
            output_path=args.output,
            box_size=args.size,
            border=args.border,
            error_level=args.error,
        )
        print(f"QR code saved to: {out}")
    except Exception as e:
        print(f"Error generating QR code: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
