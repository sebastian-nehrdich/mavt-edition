"""MAVṬ full text: every manuscript side outside the pilot. The MS text is the OCR (two models, ft and r14, ~10% CER),
the line structure comes from the line cutter (piece rows, as crop.py uses them), Yamaguchi's text is placed on each piece
(align_mavt.py, full_aligned_yg.jsonl) and re-placed here in the pre-merge Yamaguchi stream (old_yg.json).
Lacuna before row r = Yamaguchi's text between the last placed piece of the previous row and the first placed piece of row r.
-> full/lines.json, full/lacunae_blind.json, full/dossiers/<chunk>.md, full/dossiers/manifest.json"""
import json, re, os, unicodedata, statistics, difflib, collections
import edlib
from indic_transliteration import sanscript as S
H = "~/data/mavt-emend"; MS = "/mnt2/data/sanskrit-manuscripts/madhyantavibhagatika"
OUT = f"{H}/full"; os.makedirs(f"{OUT}/dossiers", exist_ok=True)
LET = "a-zāīūṛṝḷḹṃḥṅñṭḍṇśṣ"
AKS = re.compile(r"(?:[kgcjṭḍtdpbṅñṇnmyrlvśṣsh]h?)*(?:ai|au|[aāiīuūṛṝḷḹeo])[ṃḥ]?|[kgcjṭḍtdpbṅñṇnmyrlvśṣsh]h?(?=$)")
def letters(s): return re.sub(f"[^{LET}]", "", unicodedata.normalize("NFC", (s or "").lower()))
def n_aks(s): return len(AKS.findall(letters(s)))
def iast(dev): return unicodedata.normalize("NFC", S.transliterate(dev or "", S.DEVANAGARI, S.IAST))

PILOT = {s for c in [["MAVT_e057_1", "MAVT_e057_2"], ["MAVT_e058_1"], ["MAVT_e060_2"], ["MAVT_e061_1"], ["MAVT_e062_2"], ["MAVT_e063_1"], ["MAVT_e059_2"]] for s in c}

# Yamaguchi stream (pre-merge), cleaned of his markers as in build_lacunae.py
YG = json.load(open("~/data/mavt-ch4/old_yg.json"))
EDMARK = re.compile(r"\[Tib\.[^\]]*\]?|\[\d+\]|\(\d+, ?[ab]\)?|\[[a-g]\)|\[[A-Z][^\]]*\]|\b[IVX]+\.\s?\d+\s?[a-d]?\b")
for s in YG: s["clean"] = re.sub(r"\s{2,}", " ", EDMARK.sub(" ", unicodedata.normalize("NFC", s["original"]))).replace("[", "").replace("]", "")
YL, YM = [], []
for i, s in enumerate(YG):
    for j, ch in enumerate(s["clean"]):
        c = letters(ch)
        if c: YL.append(c); YM.append((i, j))
YL = "".join(YL)
def text_between(a, b):
    if b <= a: return ""
    (i0, j0), (i1, j1) = YM[a], YM[b - 1]
    if i0 == i1: return YG[i0]["clean"][j0:j1 + 1].strip()
    parts = [YG[i0]["clean"][j0:]] + [YG[k]["clean"] for k in range(i0 + 1, i1)] + [YG[i1]["clean"][:j1 + 1]]
    return " ".join(p.strip() for p in parts).strip()
def segs_between(a, b): return sorted({YG[YM[i][0]]["segmentnr"] for i in range(a, b)}, key=lambda x: int(x.split(":")[1])) if b > a else []
def place(q, lo, hi):
    lo, hi = max(0, lo), min(len(YL), hi)
    r = edlib.align(q, YL[lo:hi], mode="HW", task="locations")
    s, e = r["locations"][0]; return lo + s, lo + e + 1, r["editDistance"] / max(1, len(q))

sides = [json.loads(l) for l in open(f"{MS}/reedition/sides.jsonl")]
al = collections.defaultdict(dict)
for l in open(f"{MS}/lines/full_aligned_yg.jsonl"):
    r = json.loads(l); al[r["side"]][r["ident"]] = r

# per side: rows of pieces (cutter rows), each piece with its Yamaguchi text placed in the stream
side_rows = {}
for sd in sides:
    sid = sd["side"]; ft = {p["piece"]: p for p in sd["ocr"]["ft"]["lines"]}; r14 = {p["piece"]: p for p in sd["ocr"]["r14"]["lines"]}
    rows = collections.defaultdict(list)
    for pid, p in ft.items():
        a = al[sid].get(pid, {}); xs = [q[0] for q in p["quad"]]
        rows[p["row"]].append({"piece": pid, "half": p["half"], "x0": min(xs), "x1": max(xs), "ft": iast(p["text"]), "r14": iast(r14.get(pid, {}).get("text", "")),
                               "placed": bool(a.get("placed")), "etext": a.get("etext", "") if a.get("placed") else ""})
    side_rows[sid] = {k: sorted(v, key=lambda p: p["x0"]) for k, v in rows.items()}

# place every placed piece's Yamaguchi text in the old stream, in leaf order; sides ordered by the stream
def side_start(sid):
    for k in sorted(side_rows[sid]):
        for p in side_rows[sid][k]:
            if p["etext"] and len(letters(p["etext"])) >= 15:
                s, e, c = place(letters(p["etext"]), 0, len(YL))
                if c < 0.25: return s
    return None
order = [sd["side"] for sd in sorted(sides, key=lambda sd: sd["yamaguchi"]["stream_range"][0]) if sd["side"] != "MAVT_e004_1"]   # whole-side placement (align_mavt.py)
lines, pos = [], 0
for sid in order:
    for k in sorted(side_rows[sid]):
        ps = side_rows[sid][k]; placed = []
        for p in ps:
            q = letters(p["etext"])
            if len(q) < 6: continue
            s, e, c = place(q, pos - 200, pos + 6000)
            if c > 0.25: s, e, c = place(q, 0, len(YL))
            if c <= 0.25: p["yg"] = [s, e]; placed.append(p)
        if not placed: continue
        a, b = min(p["yg"][0] for p in placed), max(p["yg"][1] for p in placed)
        lines.append({"line": f"{sid}_l{k}", "side": sid, "row": k, "yg": [a, b], "pieces": ps,
                      "ft": " ".join(p["ft"] for p in ps), "r14": " ".join(p["r14"] for p in ps),
                      "x0": min(p["x0"] for p in ps), "x1": max(p["x1"] for p in ps),
                      "first_piece_placed": ps[0].get("yg") is not None, "last_piece_placed": ps[-1].get("yg") is not None})
        pos = b
for l in lines:
    l["yg_text"] = text_between(*l["yg"]); l["yg_segs"] = segs_between(*l["yg"])

# lacunae: Yamaguchi's text between consecutive lines (same side or side change), outside the pilot sides
lac = []
for p, l in zip(lines, lines[1:]):
    if l["side"] in PILOT: continue
    gap = l["yg"][0] - p["yg"][1]
    if gap < -20 or gap > 400: l["order_problem"] = gap; continue
    ytxt = text_between(p["yg"][1], l["yg"][0]) if gap > 0 else ""
    lac.append({"id": f"F{len(lac) + 1:04d}", "line": l["line"], "side": l["side"], "row": l["row"], "prev_line": p["line"],
                "before": p["yg_text"][-160:], "after": l["yg_text"][:160], "before_ocr": p["ft"][-120:], "after_ocr": l["ft"][:120],
                "yamaguchi": ytxt, "yamaguchi_segs": segs_between(p["yg"][1], max(p["yg"][1], l["yg"][0])), "yg_letters": max(0, gap), "yg_aks": n_aks(ytxt),
                "prev_last_unplaced": not p["last_piece_placed"], "first_unplaced": not l["first_piece_placed"],
                "x0": l["x0"], "ppa": (l["x1"] - l["x0"]) / max(1, n_aks(l["ft"]))})
# image size: X0 (left text margin, outside the photo) per side, calibrated on Yamaguchi's own supplements of that side
by_side = collections.defaultdict(list)
for x in lac:
    if x["yg_aks"] > 0 and not x["prev_last_unplaced"] and not x["first_unplaced"]: by_side[x["side"]].append(x["x0"] - x["yg_aks"] * x["ppa"])
glob_X0 = statistics.median(v for vs in by_side.values() for v in vs)
for x in lac:
    vs = by_side.get(x["side"], []); X0 = statistics.median(vs) if len(vs) >= 3 else glob_X0
    x["img_est_aks"] = max(0, round((x["x0"] - X0) / x["ppa"])); x["img_text_start_px"] = int(x["x0"]); x["img_px_per_aks"] = round(x["ppa"], 1)
    x["X0_side"] = round(X0); x.pop("x0"); x.pop("ppa")
# keep real lacunae: Yamaguchi supplies something, or the image shows lost space
lac = [x for x in lac if x["yg_aks"] >= 2 or x["img_est_aks"] >= 4]
for k, x in enumerate(lac): x["id"] = f"F{k + 1:04d}"
json.dump(lines, open(f"{OUT}/lines.json", "w"), ensure_ascii=False, indent=1)
json.dump(lac, open(f"{OUT}/lacunae_blind.json", "w"), ensure_ascii=False, indent=1)

# ---------- dossiers ----------
bo = json.load(open(f"{H}/index/d4032.json")); bpos = {s["seg"]: i for i, s in enumerate(bo)}
yg2bo = json.load(open(f"{H}/index/yg2bo.json"))
yrows = {l.split("\t", 1)[0]: l.rstrip("\n").split("\t", 1)[1] for l in open(f"{H}/index/yamaguchi.tsv")}
def lmap(t):
    L, M = [], []
    for i, ch in enumerate(t.lower()):
        if re.match(f"[{LET}]", ch): L.append(ch); M.append(i)
    return "".join(L)
def diffs(ft, r14, yg):
    """places where both OCR readings agree with each other against Yamaguchi (OCR noise mostly filtered out)"""
    a, b, c = lmap(ft), lmap(yg), lmap(r14); out = []; n_ft_only = 0
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal": continue
        ctx = a[max(0, i1 - 8):i1] + a[i1:i2] + a[i2:i2 + 8]
        if len(ctx) >= 12 and edlib.align(ctx, c, mode="HW")["editDistance"] <= 1:
            out.append(f"- OCR `…{a[max(0, i1 - 12):i1]}[{a[i1:i2]}]{a[i2:i2 + 12]}…` / Yamaguchi `…{b[max(0, j1 - 12):j1]}[{b[j1:j2]}]{b[j2:j2 + 12]}…`")
        else: n_ft_only += 1
    return out, n_ft_only
def tib_for(segs):
    ids = set()
    for s in segs: ids.update(yg2bo.get(s, []))
    ix = sorted(bpos[i] for i in ids if i in bpos)
    if not ix: return []
    return [f"`{bo[i]['seg']}` {bo[i]['text']}" for i in range(max(0, ix[0] - 1), min(len(bo), ix[-1] + 2))]

lac_by_line = {x["line"]: x for x in lac}
todo = [s for s in order if s not in PILOT]
CH = [todo[i:i + 2] for i in range(0, len(todo), 2)]
man = []
for chunk in CH:
    name = "f_" + chunk[0].replace("MAVT_", ""); L = [l for l in lines if l["side"] in chunk]
    if not L: continue
    segs = sorted({s for l in L for s in l["yg_segs"]} | {s for l in L if l["line"] in lac_by_line for s in lac_by_line[l["line"]]["yamaguchi_segs"]}, key=lambda x: int(x.split(":")[1]))
    md = [f"# Dossier {name}: Madhyāntavibhāgaṭīkā, NGMPP A 38/10 side(s) {', '.join(chunk)}", "",
          "Images: `/mnt2/data/sanskrit-manuscripts/madhyantavibhagatika/folios/<side>.jpg`; one line with its lost left end: `python3 tools/crop.py <side> <line>`; a readable window: `--at <x>`.", "",
          "**The MS text here is machine OCR**, two models (`ft`, `r14`), about 10% of letters wrong, and both models were trained on Yamaguchi's text for most sides, so they lean towards him. Use the OCR to find your place; for any reading that matters, look at the image.", ""]
    for l in L:
        x = lac_by_line.get(l["line"])
        md.append(f"## {l['line']} (side {l['side']}, line {l['row']})")
        if x:
            yw = x["yamaguchi"].split()
            md += [f"### Lacuna {x['id']} (lost stretch before the preserved text of this line; the previous line is {x['prev_line']})",
                   f"- Before (Yamaguchi's text of the end of the previous line): `…{x['before'][-90:]}`  (OCR: `…{x['before_ocr'][-70:]}`)",
                   f"- After (Yamaguchi's text of the preserved start of this line): `{x['after'][:90]}…`  (OCR: `{x['after_ocr'][:70]}…`)",
                   f"- Yamaguchi's supplement: **{x['yamaguchi'] or '(nothing)'}** ({x['yg_aks']} akṣaras; Yamaguchi segments {', '.join(s.split(':')[1] for s in x['yamaguchi_segs'])})",
                   (f"- **Joins (fixed):** `…{x['before'][-25:]}‖{yw[0]}` and `{yw[-1]}‖{x['after'][:25]}…`. Yamaguchi's first piece `{yw[0]}` completes the last word before the break and his last piece `{yw[-1]}` runs into the first preserved word. Keep these pieces unless you change that very word and say why." if yw else "- Yamaguchi supplies nothing here: check on the image whether anything is lost."),
                   f"- Size measured on the image: about **{x['img_est_aks']} akṣaras** (±4; preserved text starts at x={x['img_text_start_px']} px, {x['img_px_per_aks']} px per akṣara; the side's text margin is estimated at x={x['X0_side']} px, often outside the photograph)"]
            if x["prev_last_unplaced"] or x["first_unplaced"]:
                md.append("- **Caution:** an OCR piece at this break could not be placed in Yamaguchi's text, so part of the stretch may in fact be preserved on the leaf (or the leaf may be damaged elsewhere). Look at the image before you reconstruct.")
            md.append("")
        md += ["### MS line, OCR (ft)", l["ft"], "", "### MS line, OCR (r14)", l["r14"], "",
               f"### Yamaguchi for the same stretch (segments {', '.join(s.split(':')[1] for s in l['yg_segs'])})", l["yg_text"], ""]
        d, k = diffs(l["ft"], l["r14"], l["yg_text"])
        md += ["### Where both OCR readings agree against Yamaguchi (automatic; many are orthography or shared OCR errors)"] + (d or ["- none"]) + ([f"- ({k} more places where only one OCR differs: OCR noise, not listed)"] if k else []) + [""]
    md += ["## Yamaguchi's text of the whole stretch (segment ids; his supplements are in it unmarked)"] + [f"- `{s.split(':')[1]}` {yrows.get(s, '')}" for s in segs] + [""]
    md += ["## Tibetan translation D4032 for this stretch (automatic alignment; neighbours included)"] + (tib_for(segs) or ["(no aligned Tibetan: use `python3 tools/tib.py --yg <seg>` or search)"]) + [""]
    open(f"{OUT}/dossiers/{name}.md", "w").write("\n".join(md))
    man.append({"chunk": name, "sides": chunk, "lacunae": [lac_by_line[l["line"]]["id"] for l in L if l["line"] in lac_by_line]})
json.dump(man, open(f"{OUT}/dossiers/manifest.json", "w"), indent=1)
print("sides ordered", len(order), "not placed", [s["side"] for s in sides if s["side"] not in order])
OP = [(l["line"], l["order_problem"]) for l in lines if "order_problem" in l]
print("lines", len(lines), "lacunae", len(lac), "chunks", len(man), "order problems", len(OP), OP[:30])
print("X0 global", round(glob_X0), "img est - yg aks median abs", statistics.median(abs(x["img_est_aks"] - x["yg_aks"]) for x in lac))
print("yg aks distribution", statistics.quantiles([x["yg_aks"] for x in lac], n=10))
