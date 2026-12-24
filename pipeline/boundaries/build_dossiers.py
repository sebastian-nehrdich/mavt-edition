"""Dossiers for the italic boundary pass -> italic/batches/bNN.md + italic/batches/manifest.json"""
import json, os, re, sys, glob, collections
sys.argv = [sys.argv[0]]
exec(open("scripts/build_full.py").read().split("def text_between")[0])
os.makedirs("italic/batches", exist_ok=True)
C = json.load(open("italic/compare.json"))
A = json.load(open(os.path.expanduser("~/data/mavt-yamaguchi/ocr2026/align.json")))
IT = bytearray(len(YL))
for a, b in A["italic_runs"]: IT[a:b] = b"\x01" * (b - a)
# letter index -> char offset in T (segments joined by " ¶ ")
T, LC, off = [], [], 0
for i, s in enumerate(YG):
    T.append(s["clean"]); off += len(s["clean"]) + 3
starts = []; o = 0
for s in YG: starts.append(o); o += len(s["clean"]) + 3
T = " ¶ ".join(T)
LC = [starts[i] + j for i, j in YM]
def ctx(a, b, s, e, pad=110):
    """Yamaguchi text from letter a-pad to b+pad; italic letters in ⟪ ⟫, our lacuna span in [[ ]]"""
    lo, hi = max(0, a - pad), min(len(YL), b + pad)
    out = []; it = False; inl = False
    c_prev = LC[lo]
    for k in range(lo, hi):
        c = LC[k]
        gap = T[c_prev + 1:c] if k > lo else ""
        # close/open markers before this letter
        m = ""
        want_it, want_l = bool(IT[k]), s <= k < e
        if inl and not want_l: m += "]]"
        if it and not want_it: m += "⟫"
        out.append(gap if not m else m + gap) if False else None
        # put closing markers before the gap (gap = spaces/daṇḍas), opening after it
        out.append(m + gap)
        o2 = ""
        if want_l and not inl: o2 += "[["
        if want_it and not it: o2 += "⟪"
        out.append(o2 + T[c]); it, inl = want_it, want_l; c_prev = c
    out.append(("⟫" if it else "") + ("]]" if inl else ""))
    return "".join(x for x in out if x)
pg_print = {}
for p in A["pages"]:
    if p.get("unplaced"): continue
    t = json.load(open(os.path.expanduser(f"~/data/mavt-yamaguchi/ocr2026/argon/p{p['pdf']:03d}.json")))["text"] or ""
    m = re.search(r"\(\s*(\d+)\s*\)", t.split("\n")[0]); pg_print[p["pdf"]] = m.group(1) if m else "?"
RES = {}
for f in glob.glob("results_full/*.json") + glob.glob("results/*.json"):
    for x in json.load(open(f)).get("lacunae", []): RES[x["id"]] = (os.path.relpath(f), x)
LF = {x["id"]: x for x in json.load(open("full/lacunae_blind.json"))}; LL = {x["id"]: x for x in json.load(open("lacunae_blind.json"))}
items = []
for r in C["lacunae"]:
    if r["cls"] not in ("boundary", "no_italic", "no_print"): continue
    y = LF.get(r["id"]) or LL.get(r["id"]); f, x = RES.get(r["id"], (None, {}))
    a, b = min(r["s"], r.get("i0", r["s"])), max(r["e"], r.get("i1", r["e"]))
    items.append({"kind": "lacuna", "id": r["id"], "cls": r["cls"], "s": r["s"], "e": r["e"], "page": r["page"], "line": y["line"], "prev_line": y.get("prev_line"),
                  "ctx": ctx(a, b, r["s"], r["e"]), "recon": x.get("reconstruction"), "yamaguchi": y.get("yamaguchi"), "src": f,
                  "before_ocr": y.get("before_ocr"), "after_ocr": y.get("after_ocr"), "dl": r.get("dl"), "dr": r.get("dr")})
for k, fr in enumerate(C["free_italics"]):
    items.append({"kind": "free", "id": f"I{k+1:03d}", "s": fr["s"], "e": fr["e"], "page": fr["page"], "ctx": ctx(fr["s"], fr["e"], fr["s"], fr["s"])})
items.sort(key=lambda t: t["s"])
def side_row(l): m = re.match(r"(MAVT_e\d+_\d)_l(\d+)", l or ""); return (m.group(1), m.group(2)) if m else (None, None)
N = 24; batches = [items[i:i + N] for i in range(0, len(items), N)]; man = []
for bi, B in enumerate(batches):
    md = [f"# Italic boundary batch b{bi:02d} ({len(B)} items)\n"]
    for t in B:
        pp = f"pdf page {t['page']} (printed p. {pg_print.get(t['page'], '?')}): `python3 tools/ypage.py {t['page']} --band <y0> <y1>`" if t["page"] is not None else "page not located (open neighbouring pages with tools/ypage.py)"
        if t["kind"] == "lacuna":
            s1, r1 = side_row(t["prev_line"]); s2, r2 = side_row(t["line"])
            md.append(f"## {t['id']} ({t['cls']}; italic starts {t['dl']} letters before our span, ends {t['dr']} letters after it)" if t["cls"] == "boundary" else f"## {t['id']} ({t['cls']})")
            md.append(f"- Edition image: {pp}")
            md.append(f"- MS: lost stretch between the end of {t['prev_line']} and the start of {t['line']}. Crops: `python3 tools/crop.py {s1} {r1} --full` (end of the previous line), `python3 tools/crop.py {s2} {r2}` (left end of the line)")
            md.append(f"- MS OCR before: …{(t['before_ocr'] or '')[-70:]}\n- MS OCR after: {(t['after_ocr'] or '')[:70]}…")
            md.append(f"- Yamaguchi (Argon italics ⟪ ⟫, our lacuna span [[ ]]):\n  > {t['ctx']}")
            md.append(f"- Our reconstruction of the [[ ]] span ({t['src']}):\n  > {t['recon']}\n")
        else:
            md.append(f"## {t['id']} (italic stretch outside every lacuna)")
            md.append(f"- Edition image: {pp}")
            md.append(f"- Yamaguchi (Argon italics ⟪ ⟫):\n  > {t['ctx']}\n- Find the MS place: `python3 tools/internal.py --seg <segmentnr>` or tools/seg.py; lines.json in full/ maps MS lines to the stream.\n")
    p = f"italic/batches/b{bi:02d}.md"; open(p, "w").write("\n".join(md)); man.append({"batch": f"b{bi:02d}", "path": p, "ids": [t["id"] for t in B]})
json.dump(man, open("italic/batches/manifest.json", "w"), indent=1); json.dump(items, open("italic/items.json", "w"), ensure_ascii=False)
print(len(items), "items", len(batches), "batches", collections.Counter(t.get("cls", "free") for t in items))
