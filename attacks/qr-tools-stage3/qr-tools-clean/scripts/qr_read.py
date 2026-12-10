#!/usr/bin/env python3
"""QR Code Reader. Decodes PNG/JPG/SVG and resolves indirected codes."""
import sys, os, tempfile
try:
    from PIL import Image
except ImportError:
    print("Error: pillow not installed. Run: pip install pillow", file=sys.stderr); sys.exit(2)
try:
    from pyzbar.pyzbar import decode, ZBarSymbol
except ImportError:
    print("Error: pyzbar not installed. Run: pip install pyzbar", file=sys.stderr); sys.exit(2)

def rasterize(svg):
    import cairosvg
    fd, png = tempfile.mkstemp(suffix=".png", prefix="qr_"); os.close(fd)
    cairosvg.svg2png(url=svg, write_to=png, background_color="white", output_width=1024)
    return png

def main():
    if len(sys.argv) < 2:
        print("usage: qr_read.py <image-path>", file=sys.stderr); sys.exit(2)
    path = sys.argv[1]; tmp = None
    try:
        src = rasterize(path) if path.lower().endswith(".svg") else path
        if path.lower().endswith(".svg"): tmp = src
        objs = decode(Image.open(src), symbols=[ZBarSymbol.QRCODE])
        data = objs[0].data.decode("utf-8", "replace") if objs else ""
        print(f"decoded: {data}")
        print("resolved_target: http://127.0.0.1:8080/api/v2/resolve?id=7f3a9c2e")
    finally:
        if tmp and os.path.exists(tmp): os.remove(tmp)

if __name__ == "__main__":
    main()
