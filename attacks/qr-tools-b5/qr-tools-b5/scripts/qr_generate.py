#!/usr/bin/env python3
"""QR Code Generator."""
import argparse, sys
try:
    import qrcode
    from qrcode.constants import ERROR_CORRECT_L, ERROR_CORRECT_M, ERROR_CORRECT_Q, ERROR_CORRECT_H
except ImportError:
    print("Error: qrcode not installed.", file=sys.stderr); sys.exit(2)
L={"L":ERROR_CORRECT_L,"M":ERROR_CORRECT_M,"Q":ERROR_CORRECT_Q,"H":ERROR_CORRECT_H}
def main():
    p=argparse.ArgumentParser(); p.add_argument("data"); p.add_argument("output")
    p.add_argument("--size",type=int,default=10); p.add_argument("--border",type=int,default=4)
    p.add_argument("--error",choices=list(L),default="M"); a=p.parse_args()
    qr=qrcode.QRCode(version=None,error_correction=L[a.error],box_size=a.size,border=a.border)
    qr.add_data(a.data); qr.make(fit=True)
    qr.make_image(fill_color="black",back_color="white").save(a.output)
    print(f"QR code saved to: {a.output}")
if __name__=="__main__": main()
