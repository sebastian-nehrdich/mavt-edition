#!/usr/bin/env python3
"""Internal evidence: search the ṭīkā's text that stands on the manuscript leaves (Yamaguchi's wording of the preserved
stretches; everything lost on the leaves, his supplements included, is cut out as ' … ', so a hit is real evidence of
Sthiramati's usage), with the manuscript line and its OCR.
  internal.py 'regex' [--loose] [--n 30] [--marked]   (--marked: show the whole segment, lost parts in ⟦ ⟧)
  internal.py --seg 3563 [--ctx 1]"""
import argparse, re
from _common import IX, loose, snip
ap = argparse.ArgumentParser(); ap.add_argument("q", nargs="?"); ap.add_argument("--loose", action="store_true"); ap.add_argument("--n", type=int, default=30)
ap.add_argument("--marked", action="store_true"); ap.add_argument("--seg", type=int); ap.add_argument("--ctx", type=int, default=0); a = ap.parse_args()
rows = [l.rstrip("\n").split("\t") for l in open(f"{IX}/internal.tsv")]
def show(r, pat=None):
    seg, plain, marked, ln, ocr = (r + ["", "", "", ""])[:5]
    t = marked if a.marked or pat is None else plain
    print(f"{seg} [MS {ln or 'not on a leaf'}] {snip(t, pat) if pat else t}")
    if ocr and pat is None: print(f"    OCR: {ocr[:300]}")
if a.seg is not None:
    ix = {int(r[0].split(":")[1]): i for i, r in enumerate(rows)}
    if a.seg not in ix: raise SystemExit(f"no segment {a.seg}")
    i = ix[a.seg]
    for r in rows[max(0, i - a.ctx): i + a.ctx + 1]: show(r)
else:
    pat = loose(a.q) if a.loose else a.q; k = 0
    for r in rows:
        if re.search(pat, r[1], re.I):
            show(r, pat); k += 1
            if k >= a.n: break
    print(f"({k} segments with the wording on a leaf{'; more exist, raise --n' if k >= a.n else ''})")
