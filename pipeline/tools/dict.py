#!/usr/bin/env python3
"""MITRA dictionary (dictionary.dharmamitra.org): senses and attested renderings with counts.
  dict.py --lang bo "dran pa nye bar bzhag pa" "rnam par g.yeng ba"     (Tibetan headwords, Wylie)
  dict.py --lang sa smṛtyupasthāna vikṣepa                              (Sanskrit, IAST stem form)"""
import sys, argparse
sys.path.insert(0, "<dharmamitra-skill>/scripts")
import research as R
ap = argparse.ArgumentParser(); ap.add_argument("--lang", required=True, choices=["bo", "sa"]); ap.add_argument("words", nargs="+"); a = ap.parse_args()
print(R.dictionary(a.lang, a.words))
