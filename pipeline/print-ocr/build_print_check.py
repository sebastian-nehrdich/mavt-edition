"""Dossiers for the letter check: base vs Argon vs MITRA places not explained by Stanley/corrigenda -> lettercheck/batches/cNN.md"""
import json, os, re, sys, collections
sys.argv = [sys.argv[0]]
exec(open("scripts/build_full.py").read().split("def text_between")[0])
T = " ¶ ".join(s["clean"] for s in YG); st = []; o = 0
for s in YG: st.append(o); o += len(s["clean"]) + 3
LC = [st[i] + j for i, j in YM]
V = [v for v in json.load(open(os.path.expanduser("~/data/mavt-yamaguchi/ocr2026/vote.json"))) if v["cls"] in ("both", "argon", "split") and not v.get("prov")]
def ctx(s, e):
    c0, c1 = LC[s], LC[e - 1] + 1 if e > s else LC[s]
    a = T.rfind(" ", 0, max(0, c0 - 60)); b = T.find(" ", c1 + 60)
    return (T[a + 1:c0] + "«" + T[c0:c1] + "»" + T[c1:b if b > 0 else None]).strip()
pg_print = {}
for p in json.load(open(os.path.expanduser("~/data/mavt-yamaguchi/ocr2026/align.json")))["pages"]:
    if p.get("unplaced"): continue
    t = json.load(open(os.path.expanduser(f"~/data/mavt-yamaguchi/ocr2026/argon/p{p['pdf']:03d}.json")))["text"] or ""
    m = re.search(r"\(\s*(\d+)\s*\)", t.split("\n")[0]); pg_print[p["pdf"]] = m.group(1) if m else "?"
items = []
for k, v in enumerate(V):
    items.append({"id": f"P{k+1:04d}", **v, "ctx": ctx(v["s"], max(v["e"], v["s"] + 1)), "printed": pg_print.get(v["pdf"])})
N = 25; man = []
for bi in range(0, len(items), N):
    B = items[bi:bi + N]; md = [f"# Letter check batch c{bi//N:02d} ({len(B)} places)\n"]
    for t in B:
        md.append(f"## {t['id']} (pdf page {t['pdf']}, printed p. {t['printed']}; {t['cls']})")
        md.append(f"- Our base text: {t['ctx']}")
        md.append(f"- Letters (no spaces, modern IAST) at «»: base `{t['base']}` | Argon `{t['argon']}` | MITRA `{t['mitra']}`\n")
    p = f"lettercheck/batches/c{bi//N:02d}.md"; open(p, "w").write("\n".join(md)); man.append({"batch": f"c{bi//N:02d}", "ids": [t["id"] for t in B]})
json.dump(items, open("lettercheck/items.json", "w"), ensure_ascii=False); json.dump(man, open("lettercheck/batches/manifest.json", "w"))
print(len(items), "places", len(man), "batches", collections.Counter(t["cls"] for t in items))
