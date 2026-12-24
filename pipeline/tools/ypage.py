#!/usr/bin/env python3
"""A page of Yamaguchi's 1934 print as an image file to open with the Read tool.
  ypage.py 90            pdf page 90 (whole page, 2400 px high)
  ypage.py 90 --top / --bottom   upper or lower 55% of the page, enlarged (to read italic boundaries letter by letter)
  ypage.py 90 --band 0.30 0.45   a horizontal band (fractions of the page height), enlarged"""
import sys, os
from PIL import Image
D = os.path.expanduser("~/data/mavt-yamaguchi/ocr2026/pages"); C = os.path.expanduser("~/data/mavt-emend/crops")
pg = int(sys.argv[1]); f = f"{D}/p{pg:03d}.png"; a = sys.argv[2:]
if not a: print(f); raise SystemExit
im = Image.open(f); H = im.height
y0, y1 = (0, .55) if a[0] == "--top" else (.45, 1) if a[0] == "--bottom" else (float(a[1]), float(a[2]))
c = im.crop((0, int(y0 * H), im.width, int(y1 * H)))
c = c.resize((int(c.width * 1.4), int(c.height * 1.4)))
out = f"{C}/yg_p{pg:03d}_{int(y0*100)}_{int(y1*100)}.png"; c.save(out); print(out)
