"""Locate the November changes to the base (Stanley emendations, corrigenda, merge votes) in YL -> prov.json [{s,e,kind,old,new}]"""
import json, os, sys, re, edlib
sys.argv = [sys.argv[0]]
exec(open(os.path.expanduser("~/data/mavt-emend/scripts/build_full.py")).read().split("def text_between")[0])
R = os.path.expanduser("~/data/mavt-yamaguchi"); out = []
def locate(ctx, new):
    q = letters(ctx); n = letters(new)
    if len(q) < 8: return None
    r = edlib.align(q, YL, mode="HW", task="locations")
    if r["editDistance"] / len(q) > 0.1: return None
    s, e = r["locations"][0]; e += 1; k = YL.find(n, s, e) if n else -1
    return (k, k + len(n)) if k >= 0 else (s, e)
for a in json.load(open(f"{R}/work_scan/stanley_log.json"))["applied"]:
    p = locate(a.get("seg_text", ""), a["new"])
    if p: out.append({"s": p[0], "e": p[1], "kind": "stanley", "old": a["old"], "new": a["new"], "quote": a.get("quote", "")[:300]})
ap = json.load(open(f"{R}/work_merge/applied.json"))
for k in ("corr", "merge", "manual"):
    for a in ap.get(k, []):
        new = a.get("new") or a.get("alt") or a.get("correct") or ""; ctx = a.get("seg_text") or a.get("new_text") or a.get("text") or new
        p = locate(ctx if len(letters(ctx)) >= 8 else new, new)
        if p: out.append({"s": p[0], "e": p[1], "kind": k, "old": a.get("old") or a.get("wrong") or a.get("scan"), "new": new})
json.dump(out, open("prov.json", "w"), ensure_ascii=False); import collections; print(len(out), collections.Counter(x["kind"] for x in out))
