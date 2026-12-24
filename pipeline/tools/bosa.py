#!/usr/bin/env python3
"""Tibetan -> Sanskrit: sentence pairs of MITRA-parallel v3 (616,188 aligned Tibetan/Sanskrit sentence pairs from the
whole canon, the ṭīkā's own pairs left out). Shows how a Tibetan wording renders Sanskrit elsewhere.
  bosa.py "wylie regex"                 Tibetan side contains this (Wylie, as in D4032)
  bosa.py "wylie regex" --sa "regex"    and the Sanskrit side contains this
  bosa.py --sa "regex"                  Sanskrit side only (what Tibetan renders a Sanskrit word)
  --file BO_T06_D4027                   only pairs whose Tibetan text id starts with this (D4027 = the bhāṣya)
  --n 25"""
import argparse, json, re
from _common import IX, grep, snip
ap = argparse.ArgumentParser(); ap.add_argument("bo", nargs="?", default=""); ap.add_argument("--sa", default=""); ap.add_argument("--file", default=""); ap.add_argument("--n", type=int, default=25)
a = ap.parse_args(); names = json.load(open(f"{IX}/sa_names.json"))
pat = f"^{re.escape(a.file) if a.file else ''}[^\\t]*\\t[^\\t]*\\t[^\\t]*{a.bo if a.bo else ''}[^\\t]*\\t" + (f".*{a.sa}" if a.sa else "")
hits = grep(pat, f"{IX}/bosa_pairs.tsv", a.n)
for l in hits:
    b, s, bt, st = l.split("\t"); fn = s.split(":")[0]
    print(f"{b} <> {s} [{names.get(fn, fn)}]\n  BO: {snip(bt, a.bo or '.', 140)}\n  SA: {snip(st, a.sa or '.', 160)}")
print(f"-- {len(hits)} pairs{' (limit reached)' if len(hits) >= a.n else ''}")
