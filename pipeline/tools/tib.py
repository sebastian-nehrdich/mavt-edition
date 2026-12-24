#!/usr/bin/env python3
"""The ṭīkā's Tibetan translation (D4032, Wylie).
  tib.py --yg 3360 [--ctx 1]     the D4032 segments aligned to Yamaguchi segment 3360 (automatic alignment: check the context)
  tib.py --seg BO_T06_D4032:190a-3 [--ctx 3]
  tib.py "wylie regex" [--n 30]  search the whole Tibetan text"""
import argparse, json, re
from _common import IX
ap = argparse.ArgumentParser(); ap.add_argument("q", nargs="?"); ap.add_argument("--yg", type=int); ap.add_argument("--seg"); ap.add_argument("--ctx", type=int, default=1); ap.add_argument("--n", type=int, default=30)
a = ap.parse_args(); bo = json.load(open(f"{IX}/d4032.json")); pos = {s["seg"]: i for i, s in enumerate(bo)}
def show(ids, ctx):
    ix = sorted(pos[i] for i in ids if i in pos)
    if not ix: print("no aligned Tibetan"); return
    for i in range(max(0, ix[0] - ctx), min(len(bo), ix[-1] + ctx + 1)): print(("* " if i in ix else "  ") + bo[i]["seg"], bo[i]["text"])
if a.yg is not None:
    m = json.load(open(f"{IX}/yg2bo.json")); ids = m.get(f"SA_T06_sthmavtyg:{a.yg}", [])
    if not ids:
        for d in range(1, 4):
            ids = m.get(f"SA_T06_sthmavtyg:{a.yg - d}", []) or m.get(f"SA_T06_sthmavtyg:{a.yg + d}", [])
            if ids: print(f"(nothing aligned to {a.yg}; nearest aligned neighbour, {d} away)"); break
    show(ids, a.ctx)
elif a.seg: show([a.seg], a.ctx)
else:
    k = 0
    for s in bo:
        if re.search(a.q, s["text"]): print(s["seg"], s["text"]); k += 1
        if k >= a.n: break
    print(f"-- {k} hits")
