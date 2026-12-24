"""Stanley 1988 notes -> positions in the Yamaguchi stream YL (same as build_edition) -> edition/stanley.json
applied (in our base text, from the Nov-2026 build) and proposed (skipped then: tentative, low confidence, guard failures; no-ops left out)."""
import json, os, re, sys, edlib, collections
sys.argv = [sys.argv[0]]
exec(open("scripts/build_full.py").read().split("def text_between")[0])
R = os.path.expanduser("~/data/mavt-yamaguchi"); L = json.load(open(f"{R}/work_scan/stanley_log.json"))
SA = json.load(open(f"{R}/work_scan/yg_scanA.json"))
def find(ctx, needle):
    q = letters(ctx); n = letters(needle)
    if len(q) < 6: q = n
    if not q: return None
    r = edlib.align(q, YL, mode="HW", task="locations")
    if r["editDistance"] / len(q) > 0.12: return None
    s, e = r["locations"][0]; e += 1
    if n:
        k = YL.find(n, max(0, s - 5), e + 5)
        if k >= 0: return k, k + len(n)
        r2 = edlib.align(n, YL[max(0, s - 5):e + 5], mode="HW", task="locations")
        if r2["editDistance"] / max(1, len(n)) <= 0.25: return max(0, s - 5) + r2["locations"][0][0], max(0, s - 5) + r2["locations"][0][1] + 1
    return s, e
out, C = [], collections.Counter()
for a in L["applied"]:
    p = find(a.get("seg_text", ""), a["new"])
    if not p: C["applied not located"] += 1; continue
    out.append({"status": "applied", "s": p[0], "e": p[1], **{k: a.get(k) for k in ("note", "quote", "old", "new", "kind", "basis", "confidence", "spage")}}); C["applied"] += 1
for a in L["skipped"]:
    why = a.get("reason", "")
    if why.startswith("no-op"): C["no-op left out"] += 1; continue
    ctx = SA[a["seg"]]["original"] if isinstance(a.get("seg"), int) and a["seg"] < len(SA) else ""
    p = find(ctx, a.get("old") or "")
    if not p: C["proposed not located"] += 1; continue
    out.append({"status": "proposed", "why_not_applied": why, "s": p[0], "e": p[1], **{k: a.get(k) for k in ("note", "quote", "old", "new", "kind", "basis", "confidence", "spage")}}); C["proposed"] += 1
json.dump(out, open("edition/stanley.json", "w"), ensure_ascii=False, indent=0); print(dict(C))
