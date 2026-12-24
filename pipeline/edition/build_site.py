"""Static site for the MAVṬ edition -> site/ (index.html, data/chN.json, etext/, tei/ via build_tei.py)"""
import json, re, os, collections, html
H = "~/data/mavt-emend"; S = f"{H}/site"
ED = json.load(open(f"{H}/edition/mavt_edition.json")); APP = {a["n"]: a for a in json.load(open(f"{H}/edition/apparatus.json"))}
BO = collections.defaultdict(list)
for p in json.load(open(f"{H}/d4032_yg_pairs.json")):
    if p["sa"]: BO[p["sa"][0]].append({"ref": p["bo"][0] + (".." + p["bo"][-1].split(":")[1] if len(p["bo"]) > 1 else ""), "text": " ".join(p["bo_text"])})
CH = [(1, "Lakṣaṇapariccheda", 0, 1308), (2, "Āvaraṇapariccheda", 1308, 2103), (3, "Tattvapariccheda", 2103, 3186),
      (4, "Pratipakṣabhāvanāpariccheda", 3186, 3904), (5, "Yānānuttaryapariccheda", 3904, len(ED))]
YGP = {s["segmentnr"]: s.get("folio") for s in json.load(open("~/data/mavt-ch4/old_yg.json"))}
LAB = {"lacuna": "lacuna", "reading": "reading", "stanley": "Stanley", "dropped": "no lacuna"}
CROPS = json.load(open(f"{H}/edition/crops.json"))
TOK = re.compile(r"(⟨[^⟩]*⟩|⟦[^⟧]*⟧|⦃[^⦄]*⦄|\[\^\d+\])")
KIND = {"⟨": "l", "⟦": "r", "⦃": "s"}
def runs(segs):
    """text -> runs [text, kind, n]; a marked run gets the number of the next note mark (a lacuna split over segments shares it)"""
    out, pend = [], []
    for s in segs:
        R = []
        for t in TOK.split(s["text"]):
            if not t: continue
            m = re.fullmatch(r"\[\^(\d+)\]", t)
            if m:
                n = int(m.group(1))
                if pend:
                    for r in pend: r[2] = n
                    pend = []
                else: R.append(["", "m", n])
            elif t[0] in KIND: r = [t[1:-1], KIND[t[0]], None]; R.append(r); pend.append(r)
            else: R.append([t, "", None])
        out.append(R)
    return out
meta = {"chapters": []}
for ch, name, a, b in CH:
    segs, notes, cnt = [], {}, collections.Counter()
    RU = runs(ED[a:b])
    for s, ru in zip(ED[a:b], RU):
        ns = [int(n) for n in re.findall(r"\[\^(\d+)\]", s["text"])]
        for n in ns:
            ap = APP[n]; notes[n] = dict(ap["d"], n=n, seg=ap["seg"], p=YGP.get(ap["seg"]), crops=CROPS.get(str(n), []))
            cnt[ap["type"]] += 1; cnt["stanley_all"] += ap["note"].count("Stanley 1988 n.")
        segs.append({"id": s["segmentnr"], "p": YGP.get(s["segmentnr"]), "r": ru, "y": s["yamaguchi"], "pl": s["plain"], "ms": s["ms"], "bo": BO.get(s["segmentnr"], [])})
    json.dump({"ch": ch, "name": name, "segs": segs, "notes": notes}, open(f"{S}/data/ch{ch}.json", "w"), ensure_ascii=False, separators=(",", ":"))
    meta["chapters"].append({"ch": ch, "name": name, "segs": len(segs), "counts": dict(cnt), "n0": min(notes, default=0), "n1": max(notes, default=0)})
json.dump(meta, open(f"{S}/data/meta.json", "w"), ensure_ascii=False, indent=1)
# plain e-text
with open(f"{S}/etext/mavt-edition.txt", "w") as fo:
    fo.write("Sthiramati, Madhyāntavibhāgaṭīkā. Working edition on the basis of Yamaguchi (1934). <...> = supplied in a lacuna of the manuscript.\n")
    for ch, name, a, b in CH:
        fo.write(f"\n# {ch}. {name}\n")
        for s in ED[a:b]:
            t = re.sub(r"\[\^\d+\]", "", s["text"]).replace("⟨", "<").replace("⟩", ">"); t = re.sub(r"[⟦⟧⦃⦄]", "", t)
            fo.write(f"{s['segmentnr']}\t{t}\n")
print(meta)
# --- numbers for stats.html
A = list(APP.values()); rep = json.load(open(f"{H}/edition/report.json"))
lac = [a for a in A if a["type"] == "lacuna"]; vs = collections.Counter()
for a in lac:
    m = re.search(r"; ([a-z ]+) against Yamaguchi\)", a["note"]); vs[m.group(1) if m else "?"] += 1
ST = json.load(open(f"{H}/edition/stanley.json"))
rows = [("Segments of the text", len(ED)), ("Segments with manuscript evidence", sum(s["ms"] for s in ED)),
        ("Lacunae reconstructed", len(lac)), ("of these, Yamaguchi's supplement kept", vs.get("same", 0)),
        ("of these, small changes to Yamaguchi's supplement", vs.get("small changes", 0)), ("of these, rewritten", vs.get("rewritten", 0)),
        ("Lacuna boundaries recut to Yamaguchi's italics", sum(v for k, v in rep.items() if k.startswith("italic pass:") and "dropped" not in k and "not found" not in k)),
        ("Stretches taken as lacunae that the leaf preserves", rep.get("italic pass: lacuna dropped (text on the leaf)", 0)),
        ("Readings where the manuscript corrects Yamaguchi", sum(a["type"] == "reading" for a in A)),
        ("Stanley's emendations in the text", sum(x["status"] == "applied" for x in ST)), ("Stanley's proposals in the apparatus only", sum(x["status"] == "proposed" for x in ST)),
        ("Places where our e-text was corrected to the print", rep.get("print check: e-text corrected", 0))]
json.dump({"rows": rows}, open(f"{H}/edition/stats.json", "w"), ensure_ascii=False, indent=1)
exec(open(f"{H}/scripts/site_html.py").read())
