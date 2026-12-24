#!/usr/bin/env python3
"""Search Yamaguchi's own text of the ṭīkā (1934 e-text; his reconstructions of lacunae are in it unmarked, so a hit
in a lost stretch is no evidence of Sthiramati's wording).  yg.py 'regex' [--loose] [--n 30] | yg.py --seg 3360 [--ctx 2]"""
import argparse, re
from _common import IX, grep, loose, snip
ap = argparse.ArgumentParser(); ap.add_argument("q", nargs="?"); ap.add_argument("--loose", action="store_true"); ap.add_argument("--n", type=int, default=30)
ap.add_argument("--seg", type=int); ap.add_argument("--ctx", type=int, default=2); a = ap.parse_args()
rows = [l.rstrip("\n").split("\t", 1) for l in open(f"{IX}/yamaguchi.tsv")]
if a.seg is not None:
    for s, t in rows[max(0, a.seg - a.ctx): a.seg + a.ctx + 1]: print(s, t)
else:
    pat = loose(a.q) if a.loose else a.q; k = 0
    for s, t in rows:
        if re.search(pat, t, re.I): print(s, snip(t, pat)); k += 1
        if k >= a.n: break
    print(f"-- {k} hits")
