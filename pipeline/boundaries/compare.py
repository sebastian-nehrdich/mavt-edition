"""Compare our lacuna spans in the Yamaguchi stream with his italic supplements (Argon OCR of the 1934 print).
-> italic/compare.json: per lacuna {id, span, italic overlap, left/right offsets, cls}; italic runs outside any lacuna."""
import json, re, os, sys, collections, edlib
sys.argv = [sys.argv[0]]
exec(open("scripts/build_full.py").read().split("def text_between")[0])
A = json.load(open(os.path.expanduser("~/data/mavt-yamaguchi/ocr2026/align.json")))
IT = bytearray(len(YL)); COV = bytearray(len(YL))
for a, b in A["italic_runs"]: IT[a:b] = b"\x01" * (b - a)
pg_of = [None] * len(YL)
for p in A["pages"]:
    if p.get("unplaced"): continue
    for k in range(p["ylo"], p["yhi"]): pg_of[k] = p["pdf"]; COV[k] = 1
lines = {l["line"]: l for l in json.load(open("full/lines.json"))}
LF = {x["id"]: x for x in json.load(open("full/lacunae_blind.json"))}
LL = {x["id"]: x for x in json.load(open("lacunae_blind.json"))}
spans = {}
for i, y in LF.items():
    p, l = lines[y["prev_line"]], lines[y["line"]]; spans[i] = (p["yg"][1], l["yg"][0], y)
for i, y in LL.items():
    l = lines.get(y["line"]); q = letters(y.get("yamaguchi", ""))
    if not l: continue
    a0 = l["yg"][0]
    if q:
        lo = max(0, a0 - len(q) - 300); r = edlib.align(q, YL[lo:a0 + 60], mode="HW", task="locations")
        if r["editDistance"] / len(q) > 0.15: continue
        spans[i] = (lo + r["locations"][0][0], lo + r["locations"][0][1] + 1, y)
    else: spans[i] = (a0, a0, y)
def ext(k, d):   # italic run containing/adjacent to k, walking in direction d
    while 0 <= k < len(IT) and IT[k]: k += d
    return k
out = []
inlac = bytearray(len(YL))
for i, (s, e, y) in sorted(spans.items(), key=lambda t: t[1][0]):
    n = max(0, e - s); it = sum(IT[s:e]) if e > s else 0
    for k in range(s, max(s, e)): inlac[k] = 1
    # italic block around the lacuna: from the first italic letter at/after s-40 that connects, simple: nearest italic edges
    W = 60
    lo, hi = max(0, s - W), min(len(YL), e + W)
    ital_idx = [k for k in range(lo, hi) if IT[k]]
    rec = {"id": i, "line": y["line"], "s": s, "e": e, "n": n, "ital_in": it, "page": pg_of[min(s, len(YL) - 1)], "covered": bool(COV[min(s, len(YL) - 1)])}
    if ital_idx:
        # connected italic block (allow gaps <= 3 upright letters, e.g. daṇḍa-free word joins) that overlaps or touches [s,e)
        blocks, cur = [], [ital_idx[0], ital_idx[0] + 1]
        for k in ital_idx[1:]:
            if k - cur[1] <= 3: cur[1] = k + 1
            else: blocks.append(cur); cur = [k, k + 1]
        blocks.append(cur)
        near = [b for b in blocks if b[0] <= e + 3 and b[1] >= s - 3] or []
        if near:
            b0, b1 = near[0][0], near[-1][1]
            if b0 == lo: b0 = ext(b0, -1) + 1
            if b1 == hi: b1 = ext(b1 - 1, 1)
            rec.update(i0=b0, i1=b1, dl=s - b0, dr=b1 - e)   # dl>0: italic starts before our lacuna; dr>0: italic ends after it
    if not rec["covered"]: cls = "no_print"
    elif n == 0 and "i0" not in rec: cls = "empty_both"
    elif "i0" not in rec: cls = "no_italic"           # Yamaguchi prints our lacuna upright
    elif abs(rec["dl"]) <= 2 and abs(rec["dr"]) <= 2: cls = "match"
    else: cls = "boundary"
    rec["cls"] = cls; rec["yg_text"] = YL[s:e]; rec["ital_text"] = YL[rec["i0"]:rec["i1"]] if "i0" in rec else ""
    out.append(rec)
# italic runs touching no lacuna
free = []
for a, b in A["italic_runs"]:
    if b - a < 4: continue
    if any(inlac[k] for k in range(max(0, a - 3), min(len(YL), b + 3))): continue
    free.append({"s": a, "e": b, "page": pg_of[a], "text": YL[a:b]})
C = collections.Counter(r["cls"] for r in out)
json.dump({"lacunae": out, "free_italics": free}, open("italic/compare.json.tmp", "w"), ensure_ascii=False, indent=0); os.replace("italic/compare.json.tmp", "italic/compare.json")
print(C, "free italic runs", len(free), sum(f["e"] - f["s"] for f in free), "letters")
bd = [r for r in out if r["cls"] == "boundary"]
print("boundary |dl|>2:", sum(abs(r["dl"]) > 2 for r in bd), "|dr|>2:", sum(abs(r["dr"]) > 2 for r in bd))
import statistics
print("median |dl|", statistics.median(abs(r["dl"]) for r in bd), "median |dr|", statistics.median(abs(r["dr"]) for r in bd))
