#!/usr/bin/env python3
"""Sanskrit corpus search (DharmaNexus Sanskrit, every text except the e-texts of the Madhyāntavibhāgaṭīkā).
  sa.py 'regex'                 PCRE, case-insensitive, on the text as printed (spaces as in each edition)
  sa.py --loose 'phrase'        the phrase with spaces, hyphens and apostrophes between any letters optional
  sa.py --file SA_T06_vmvkbh_u  only files whose name starts with this (the bhāṣya: SA_T06_vmvkbh_u)
  --n 30                        at most n hits (default 30)"""
import sys, json, argparse, re
from _common import IX, grep, loose, snip
ap = argparse.ArgumentParser(); ap.add_argument("q"); ap.add_argument("--loose", action="store_true"); ap.add_argument("--file", default=""); ap.add_argument("--n", type=int, default=30)
a = ap.parse_args(); pat = loose(a.q) if a.loose else a.q
names = json.load(open(f"{IX}/sa_names.json"))
full = (f"^{re.escape(a.file)}[^\\t]*\\t.*" if a.file else "") + pat
hits = grep(full, f"{IX}/sa_corpus.tsv", a.n * 3 if a.file else a.n)
for l in hits[:a.n]:
    seg, t = l.split("\t", 1); fn = seg.split(":")[0]
    print(f"{seg} [{names.get(fn, fn)}]\n  {snip(t, pat)}")
print(f"-- {min(len(hits), a.n)} hits{' (limit reached)' if len(hits) >= a.n else ''}")
