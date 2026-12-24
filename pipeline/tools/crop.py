#!/usr/bin/env python3
"""A manuscript line as an image file to open with the Read tool, the lost left end included.
  crop.py MAVT_e057_2 3          side, line (1-7) -> crops/MAVT_e057_2_l3.png (the left part, where the lacuna is)
  crop.py MAVT_e057_2 3 --full   the whole line (shrunk)
  crop.py MAVT_e057_2 3 --at 4000   a readable 1000 px window from x=4000
  crop.py MAVT_e057_2 3 --zoom 4000 a tight 500 px window of only this line, enlarged 2.5x (to read single akṣaras)"""
import argparse, json
from PIL import Image
from _common import H
ap = argparse.ArgumentParser(); ap.add_argument("side"); ap.add_argument("row", type=int); ap.add_argument("--full", action="store_true"); ap.add_argument("--at", type=int, help="zoom: 1000 px window starting at this x, not resized"); ap.add_argument("--zoom", type=int, help="tight zoom: 500 px window from this x, only this line, enlarged 2.5x"); a = ap.parse_args()
MS = "/mnt2/data/sanskrit-manuscripts/madhyantavibhagatika"
rec = next(json.loads(l) for l in open(f"{MS}/reedition/sides.jsonl") if json.loads(l)["side"] == a.side)
q = [p for x in rec["ocr"]["r14"]["lines"] if x["row"] == a.row for p in x["quad"]]
im = Image.open(f"{MS}/{rec['image']}")
if not q: raise SystemExit(f"no line {a.row} found by the line cutter on {a.side}; open {MS}/{rec['image']} instead")
ys = [p[1] for p in q]; xs = [p[0] for p in q]; h = max(ys) - min(ys)
pad = 0.12 if a.zoom is not None else 0.35
y0, y1 = max(0, min(ys) - pad * h), min(im.height, max(ys) + pad * h)
x0, x1 = (a.zoom, min(im.width, a.zoom + 500)) if a.zoom is not None else (a.at, min(im.width, a.at + 1000)) if a.at is not None else (0, im.width) if a.full else (0, min(im.width, min(xs) + 1400))
c = im.crop((int(x0), int(y0), int(x1), int(y1)))
if a.zoom is not None: c = c.resize((int(c.width * 2.5), int(c.height * 2.5)))
elif c.width > 2400: c = c.resize((2400, int(c.height * 2400 / c.width)))
out = f"{H}/crops/{a.side}_l{a.row}{'_z%d' % a.zoom if a.zoom is not None else '_at%d' % a.at if a.at is not None else '_full' if a.full else ''}.png"; c.save(out); print(out, f"(x {int(x0)}-{int(x1)} of {im.width}; the preserved text starts near x {int(min(xs))})")
