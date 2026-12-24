"""Letter vote: base stream YL vs Argon vs MITRA, per placed page. -> vote.json places
{pdf, s, e (YL), base, argon, mitra, cls: both|argon|mitra|split}"""
import json, re, os, sys, collections
import edlib
sys.argv = [sys.argv[0]]
src = open(os.path.expanduser("~/data/mavt-yamaguchi/ocr2026/align.py")).read().split("PAGES = sorted")[0]
exec(src)
A = json.load(open(f"{D}/align.json"))
def proj(q, lo, hi):
    """per YL position k in [lo,hi): what q has there (string, '' = deleted), insertions attached to the position after"""
    r = edlib.align(q, YL[lo:hi], mode="NW", task="path"); got = [""] * (hi - lo + 1); i = j = 0
    for n, op in re.findall(r"(\d+)([=XID])", r["cigar"]):
        for _ in range(int(n)):
            if op in "=X": got[j] += q[i]; i += 1; j += 1
            elif op == "I": got[j] += q[i]; i += 1           # extra letter in q: put it before YL[j] (attached to j)
            else: j += 1                                    # YL letter missing in q
    return got
places = []
for p in A["pages"]:
    if p.get("unplaced"): continue
    a, _ = argon(p["pdf"]); m = mitra(p["pdf"]); lo, hi = p["ylo"], p["yhi"]
    if not m or len(m) < 40: continue
    rm = edlib.align(m, YL[max(0, lo - 400):hi + 400], mode="HW", task="locations"); ms, me = rm["locations"][0]; ms += max(0, lo - 400); me += max(0, lo - 400) + 1
    # project both on the same window; outside MITRA's span count MITRA as missing (no vote)
    ga = proj(a, lo, hi)
    mlo, mhi = max(lo, ms), min(hi, me); gm_ = proj(m[max(0, 0):], ms, me) if me > ms else []
    gm = [None] * (hi - lo + 1)
    for k in range(mlo, mhi): gm[k - lo] = gm_[k - ms]
    base = [YL[k] for k in range(lo, hi)] + [""]
    diff = [k for k in range(hi - lo + 1) if ga[k] != base[k] or (gm[k] is not None and gm[k] != base[k])]
    # group into places (gap <= 2)
    groups = []
    for k in diff:
        if groups and k - groups[-1][1] <= 3: groups[-1][1] = k + 1
        else: groups.append([k, k + 1])
    for g0, g1 in groups:
        B = "".join(base[g0:g1]); Ar = "".join(ga[g0:g1])
        Mi = None if any(gm[k] is None for k in range(g0, g1)) else "".join(gm[k] for k in range(g0, g1))
        cls = ("both" if Ar == Mi else "split") if (Ar != B and Mi is not None and Mi != B) else "argon" if Ar != B else "mitra"
        places.append({"pdf": p["pdf"], "s": lo + g0, "e": lo + g1, "base": B, "argon": Ar, "mitra": Mi, "cls": cls})
json.dump(places, open(f"{D}/vote.json.tmp", "w"), ensure_ascii=False); os.replace(f"{D}/vote.json.tmp", f"{D}/vote.json")
C = collections.Counter(x["cls"] for x in places); print(len(places), C)
for x in [x for x in places if x["cls"] == "both"][:25]: print(x)
