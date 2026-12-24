#!/usr/bin/env python3
"""DharmaMitra corpus search (semantic, cross-language): e.g. a Tibetan sentence in, Sanskrit passages out.
  primary.py "wylie or tibetan or sanskrit text" [--lang sa] [--mode semantic|regular|semantic_only]
The ṭīkā's own e-texts are dropped from the hits."""
import sys, argparse, json
sys.path.insert(0, "<dharmamitra-skill>/scripts")
import research as R
ap = argparse.ArgumentParser(); ap.add_argument("q"); ap.add_argument("--lang", default="sa"); ap.add_argument("--mode", default="semantic"); a = ap.parse_args()
body = {"search_input": a.q, "input_encoding": "auto", "search_type": a.mode, "filter_source_language": a.lang, "filter_target_language": "all",
        "do_ranking": False, "max_depth": 30}
res = R.http_json(R.PRIMARY, body).get("results", [])
k = 0
for r in res:
    if str(r.get("segmentnr", "")).startswith(("SA_T06_sthmavt", "BO_T06_D4032")): continue
    if a.lang != "all" and r.get("lang") != a.lang: continue
    print(f"{r.get('segmentnr')} [{r.get('title', '')}]\n  {(r.get('text') or '')[:400]}"); k += 1
print(f"-- {k} hits")
