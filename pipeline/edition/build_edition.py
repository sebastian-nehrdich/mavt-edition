"""MAVṬ edition: Yamaguchi's text (pre-merge stream, his markers removed) with every lacuna reconstruction and every reading
of the re-edition put in, and an apparatus for each.
Lacunae: full run (F, OCR-based, after junction repair and citation audit), and on the 17 sides of the MA thesis chapter
(pilot + thesis sides) the transcription-based ones (L), which replace the F lacunae of those lines.
-> edition/mavt_edition.json (per Yamaguchi segment), edition/mavt_edition.txt (text + notes), edition/apparatus.json, edition/report.json"""
import json, re, glob, os, unicodedata, collections, bisect
import edlib
H = "~/data/mavt-emend"; OUT = f"{H}/edition"
LET = "a-zāīūṛṝḷḹṃḥṅñṭḍṇśṣ"
def letters(s): return re.sub(f"[^{LET}]", "", unicodedata.normalize("NFC", (s or "").lower()))
YG = json.load(open("~/data/mavt-ch4/old_yg.json"))
EDMARK = re.compile(r"\[Tib\.[^\]]*\]?|\[\d+\]|\(\d+, ?[ab]\)?|\[[a-g]\)|\[[A-Z][^\]]*\]|\b[IVX]+\.\s?\d+\s?[a-d]?\b")
for s in YG: s["clean"] = re.sub(r"\s{2,}", " ", EDMARK.sub(" ", unicodedata.normalize("NFC", s["original"]))).replace("[", "").replace("]", "")
# global char string G (segments joined by "\n"), letter k -> char offset
G, off = [], []; pos = 0
for s in YG: off.append(pos); G.append(s["clean"]); pos += len(s["clean"]) + 1
G = "\n".join(G); seg_of = []
for i, s in enumerate(YG): seg_of += [i] * (len(s["clean"]) + 1)
LC = [off[i] + j for i, s in enumerate(YG) for j, ch in enumerate(s["clean"]) if letters(ch)]
YL = "".join(letters(ch) for s in YG for ch in s["clean"] if letters(ch))
assert len(YL) == len(LC)
lines = {l["line"]: l for l in json.load(open(f"{H}/full/lines.json"))}
def load(pats):
    R = {}
    for p in pats:
        for f in sorted(glob.glob(f"{H}/{p}")):
            d = json.load(open(f))
            for x in d["lacunae"]: R[x["id"]] = (x, os.path.basename(f))
            for k, r in enumerate(d.get("readings", [])): R[f"{os.path.basename(f)[:-5]}#R{k}"] = (r, os.path.basename(f))
    return R
RF = load(["results_full/*.json"]); RL = load(["results/e*.json", "results/t_*.json"])
LF = {x["id"]: x for x in json.load(open(f"{H}/full/lacunae_blind.json"))}
LCK = {x["id"]: x for x in json.load(open(f"{H}/lettercheck/items.json"))} if os.path.exists(f"{H}/lettercheck/items.json") else {}
PRINTFIX = []
LL = {x["id"]: x for x in json.load(open(f"{H}/lacunae_blind.json"))}

def split_like(new, old):
    """cut `new` where `old` has segment breaks ("\n"), at the aligned place, moved to a word boundary nearby"""
    ol, om = [], []
    for i, ch in enumerate(old):
        if letters(ch): ol.append(letters(ch)); om.append(i)
    nlx, nm = [], []
    for i, ch in enumerate(new):
        if letters(ch): nlx.append(letters(ch)); nm.append(i)
    ol, nlx = "".join(ol), "".join(nlx)
    breaks = [sum(1 for j in om if j < i) for i, ch in enumerate(old) if ch == "\n"]   # letter index in old before the break
    if not nlx or not ol: return [new] + [""] * len(breaks)
    cig = edlib.align(ol, nlx, task="path")["cigar"]; o2n = [0] * (len(ol) + 1); i = j = 0
    for k, op in re.findall(r"(\d+)([=XID])", cig):
        for _ in range(int(k)):
            if op in "=X": o2n[i] = j; i += 1; j += 1
            elif op == "D": j += 1          # edlib D: extra letter in the target (new)
            else: o2n[i] = j; i += 1        # edlib I: letter of old (query) missing in new
    o2n[len(ol)] = len(nlx)
    cuts = []
    for b in breaks:
        nj = o2n[min(b, len(ol))]; c = nm[nj] if nj < len(nm) else len(new)
        w = [p for p in range(max(0, c - 12), min(len(new), c + 12) + 1) if p == len(new) or new[p] in " |"]
        c = min(w, key=lambda p: abs(p - c)) if w else c
        cuts.append(max([c] + cuts))
    parts, prev = [], 0
    for c in cuts: parts.append(new[prev:c].strip()); prev = c
    parts.append(new[prev:].strip()); return parts
rep = collections.Counter(); reps = []   # (char_start, char_end, new_text, entry)
def add(c0, c1, new, e): reps.append((c0, c1, new, e))
# --- lacunae on thesis sides (L): locate Yamaguchi's supplement in the stream near the line
L_lines = set()
for i, (x, f) in RL.items():
    if "#R" in i: continue
    y = LL[i]; l = lines.get(y["line"])
    if not l: rep["L: line not in full/lines.json"] += 1; continue
    q = letters(y["yamaguchi"]); a0 = l["yg"][0]
    if q:
        lo = max(0, a0 - len(q) - 300); r = edlib.align(q, YL[lo:a0 + 60], mode="HW", task="locations")
        if r["editDistance"] / len(q) > 0.15: rep["L: supplement not found in stream"] += 1; continue
        s, e = lo + r["locations"][0][0], lo + r["locations"][0][1] + 1
        c0, c1 = LC[s], LC[e - 1] + 1
    else:
        c0 = c1 = LC[a0]
    L_lines.add(y["line"]); add(c0, c1, x.get("reconstruction", ""), {"type": "lacuna", "id": i, "src": f, "x": x, "y": y})
# --- lacunae of the full run (F), except on lines the L lacunae cover
for i, (x, f) in RF.items():
    if "#R" in i: continue
    y = LF[i]
    if y["line"] in L_lines: rep["F replaced by L (thesis sides)"] += 1; continue
    p, l = lines[y["prev_line"]], lines[y["line"]]; s, e = p["yg"][1], l["yg"][0]
    if e > s: c0, c1 = LC[s], LC[e - 1] + 1
    else: c0 = c1 = LC[max(s, e)] if max(s, e) < len(LC) else len(G)
    add(c0, c1, x.get("reconstruction", ""), {"type": "lacuna", "id": i, "src": f, "x": x, "y": y})
# --- readings: find Yamaguchi's wording inside the line's stretch
for R in (RF, RL):
    for i, (r, f) in R.items():
        if "#R" not in i or not r.get("yamaguchi") or r.get("proposed") is None: continue
        if letters(r["proposed"]) == letters(r["yamaguchi"]) and r["proposed"].strip() == r["yamaguchi"].strip(): continue
        l = lines.get(r["line"])
        if not l: rep["reading: line unknown"] += 1; continue
        c0, c1 = LC[max(0, l["yg"][0] - 40)], LC[min(len(LC) - 1, l["yg"][1] + 40)]
        pat = r"\s*".join(re.escape(t) for t in r["yamaguchi"].split())
        m = re.search(pat, G[c0:c1])
        if not m: rep["reading: Yamaguchi wording not found"] += 1; continue
        add(c0 + m.start(), c0 + m.end(), r["proposed"], {"type": "reading", "id": i, "src": f, "x": r})
# --- lacunae the first pass missed (italic stretches outside every lacuna), italic/missed/results
ITEMS = {t["id"]: t for t in json.load(open(f"{H}/italic/items.json"))}
IRF = {}
for f in sorted(glob.glob(f"{H}/italic/results/b??.json")):
    for x in json.load(open(f))["items"]:
        if x["id"].startswith("I"): IRF[x["id"]] = x
for f in sorted(glob.glob(f"{H}/italic/missed/results/m??.json")):
    for x in json.load(open(f))["lacunae"]:
        it = ITEMS.get(x["id"]); q = letters(x.get("replace", ""))
        if not it or not q: rep["missed lacuna: no item/replace"] += 1; continue
        k0, k1 = max(0, it["s"] - 300), min(len(YL), it["e"] + 300); r = edlib.align(q, YL[k0:k1], mode="HW", task="locations")
        if r["editDistance"] > max(1, len(q) // 25): rep["missed lacuna: replace not found"] += 1; continue
        a, b = k0 + r["locations"][0][0], k0 + r["locations"][0][1] + 1
        fr = IRF.get(x["id"], {})
        y = {"line": fr.get("ms_place") or "?", "img_est_aks": fr.get("aksaras"), "yamaguchi": x.get("replace", "")}
        add(LC[a], LC[b - 1] + 1, x.get("reconstruction", ""), {"type": "lacuna", "id": x["id"], "src": os.path.basename(f), "x": x, "y": y, "missed": True})
        rep["missed lacunae added"] += 1
# --- italic boundary pass (italic/results): recut lacunae to Yamaguchi's italics as checked on the print and the leaf
IR = {}
for f in sorted(glob.glob(f"{H}/italic/results/b??.json")):
    for x in json.load(open(f))["items"]: IR[x["id"]] = x
def locate_piece(rep_txt, c0, c1):
    q = letters(rep_txt)
    if not q: return None
    k0 = max(0, bisect.bisect_left(LC, c0) - 400); k1 = min(len(YL), bisect.bisect_left(LC, c1) + 400)
    r = edlib.align(q, YL[k0:k1], mode="HW", task="locations")
    if r["editDistance"] > max(1, len(q) // 25): return None
    a, b = k0 + r["locations"][0][0], k0 + r["locations"][0][1] + 1
    return LC[a], LC[b - 1] + 1
new_reps = []
for c0, c1, new, e in reps:
    x = IR.get(e["id"]) if e["type"] == "lacuna" else None
    if not x or x.get("decision") in (None, "keep", "unclear"): new_reps.append((c0, c1, new, e)); continue
    e["italic"] = x
    if x["decision"] == "not_lost" or not x.get("pieces"):
        rep["italic pass: lacuna dropped (text on the leaf)"] += 1; e2 = dict(e, type="dropped", span=(c0, c1)); new_reps.append((c0, c0, "", e2)); continue
    locs = [locate_piece(pc.get("replace", ""), c0, c1) for pc in x["pieces"]]
    if any(l is None for l in locs): rep["italic pass: piece not found, kept old cut"] += 1; new_reps.append((c0, c1, new, e)); continue
    rep[f"italic pass: {x['decision']}"] += 1; e["span"] = (min(l[0] for l in locs), max(l[1] for l in locs))
    for k, (pc, (a, b)) in enumerate(zip(x["pieces"], locs)):
        new_reps.append((a, b, pc.get("reconstruction", ""), e if k == 0 else dict(e, piece=k)))
reps = new_reps
# --- print check (lettercheck/results): our e-text corrected to Yamaguchi's print, no note
for f in sorted(glob.glob(f"{H}/lettercheck/results/c??.json")):
    for x in json.load(open(f))["items"]:
        if x.get("verdict") != "base_wrong" or not x.get("base_words") or x.get("print") is None: continue
        it = LCK.get(x["id"])
        if not it: continue
        a0 = LC[it["s"]]; w = G[max(0, a0 - 80):a0 + 80]; k = w.find(x["base_words"])
        if k < 0: rep["print check: base words not found"] += 1; continue
        a = max(0, a0 - 80) + k; PRINTFIX.append((a, a + len(x["base_words"]), x["print"]))
        reps.append((a, a + len(x["base_words"]), x["print"], {"type": "print", "id": x["id"], "src": f}))
        rep["print check: e-text corrected"] += 1
# --- apply, skipping overlaps (a reading inside a reconstructed lacuna is dropped: the lacuna wins)
reps.sort(key=lambda t: (t[0], t[1])); kept = []; last = -1
PRI = {"lacuna": 0, "dropped": 1, "reading": 2, "print": 3}
for t in sorted(reps, key=lambda t: (t[0], PRI[t[3]["type"]])):
    if t[0] < last:
        rep[f"overlap skipped ({t[3]['type']})"] += 1
        hit = [k for k in kept if k[0] < t[1] and t[0] < k[1]] or [kept[-1]]
        if t[3]["type"] == "print": rep["print fix inside a replaced stretch (moot)"] += 1; continue
        if hit[-1][3]["type"] == t[3]["type"] and t[3]["type"] == "lacuna" and t[3].get("piece"): rep["italic piece overlaps"] += 1; continue
        if hit[-1][3]["type"] == t[3]["type"]: hit[-1][3].setdefault("alts", []).append(t[3]); rep[f"kept as other exposure ({t[3]['type']})"] += 1
        continue
    kept.append(t); last = max(last, t[1])
# --- Stanley 1988: attach to an overlapping entry, otherwise a note of its own (text unchanged: applied readings are in the base)
ST = json.load(open(f"{OUT}/stanley.json")); st_own = []
for x in sorted(ST, key=lambda x: x["s"]):
    c0, c1 = LC[x["s"]], LC[max(x["s"], x["e"] - 1)] + 1
    hit = [k for k in kept if k[0] < c1 + 1 and c0 - 1 < k[1] and k[3]["type"] in ("lacuna", "reading")]
    if hit: hit[0][3].setdefault("stanley", []).append(x); rep[f"Stanley {x['status']}: in a lacuna/reading note"] += 1; continue
    if st_own and c0 < st_own[-1][1]:
        st_own[-1][3]["stanley"].append(x); st_own[-1] = (st_own[-1][0], max(st_own[-1][1], c1), None, st_own[-1][3]); rep[f"Stanley {x['status']}: own note"] += 1; continue
    st_own.append((c0, c1, None, {"type": "stanley", "id": f"S{x['note']}", "src": "stanley", "stanley": [x]})); rep[f"Stanley {x['status']}: own note"] += 1
kept = sorted(kept + [(a, b, G[a:b], e) for a, b, _, e in st_own], key=lambda t: t[0])
out, cur, notes = [], 0, []
ST_APPLIED = [(LC[x["s"]], LC[max(x["s"], x["e"] - 1)] + 1, x) for x in ST if x["status"] == "applied"]
def yprint(c0, c1):
    """Yamaguchi's printed text for G[c0:c1]: Stanley's applied readings reversed, print-check fixes applied"""
    t = G[c0:c1]
    for a, b, x in ST_APPLIED:
        if a < c1 and c0 < b and x.get("new") and x.get("old") is not None and x["new"] in t: t = t.replace(x["new"], re.sub(r"[\[\]]", "", x["old"]), 1)
    for a, b, pr in PRINTFIX:
        if c0 <= a and b <= c1: t = t[:a - c0] + pr + t[b - c0:] if G[a:b] in t else t
    return t.replace("\n", " ")
n = 0
for c0, c1, new, e in kept:
    out.append(G[cur:c0])
    old = G[c0:c1]; nl = old.count("\n")
    if e["type"] == "print":
        out.append(new + "\n" * nl); cur = c1; continue      # a print fix never spans a segment break in practice; keep the count
    if e["type"] in ("stanley", "dropped"):
        n += 1; body = old.rstrip("\n"); tail = "\n" * (len(old) - len(body))
        if e["type"] == "stanley" and body.strip(): body = "\n".join(f"⦃{p}⦄" if p.strip() else p for p in body.split("\n"))
        out.append(body + f"[^{n}]" + tail); cur = c1
        e["n"] = n; e["yamaguchi_text"] = yprint(c0, c1); e["seg"] = YG[seg_of[min(c0, len(seg_of) - 1)]]["segmentnr"]; e.setdefault("span", (c0, c1)); notes.append(e); continue
    if nl: rep["segment boundaries inside a replaced stretch"] += nl
    parts = split_like(new.strip(), old) if nl else [new.strip()]
    if e["type"] == "lacuna": parts = [f"⟨{p}⟩" if p.strip() else "" for p in parts]
    if e["type"] == "reading": parts = [f"⟦{p}⟧" if p.strip() else "" for p in parts]
    not_last = e["type"] == "lacuna" and e.get("italic") and len(e["italic"].get("pieces") or []) > 1 and e.get("piece", 0) < len(e["italic"]["pieces"]) - 1
    if not not_last:
        n += 1; parts[-1] += f"[^{n}]"
    out.append("\n".join(parts)); cur = c1
    if not_last: continue
    e["n"] = n; e["yamaguchi_text"] = yprint(c0, c1); e["seg"] = YG[seg_of[min(c0, len(seg_of) - 1)]]["segmentnr"]; e.setdefault("span", (c0, c1)); e["text_here"] = new.strip(); notes.append(e)
out.append(G[cur:]); T = "".join(out)
rep["lacunae applied"] = sum(e["type"] == "lacuna" for e in notes); rep["readings applied"] = sum(e["type"] == "reading" for e in notes)
# --- coverage: which segments the manuscript covers (line or lacuna stretches)
cov = [0] * len(YG)
for l in lines.values():
    for k in range(l["yg"][0], l["yg"][1]): cov[seg_of[LC[k]]] = 1
for c0, c1, _, e in kept:
    if e["type"] == "lacuna":
        for c in range(c0, max(c0 + 1, c1)): cov[seg_of[min(c, len(seg_of) - 1)]] = 1
segs = T.split("\n"); assert len(segs) == len(YG), (len(segs), len(YG))
exec(open(f"{H}/scripts/joinfix.py").read()); JF_TOUCHED, JF_KEEP = jf_apply(segs, YG); rep["junction repairs (joinfix.py)"] = len(JOINFIX)
ed = [{"segmentnr": s["segmentnr"], "text": t, "plain": re.sub(r"\[\^\d+\]|[⟨⟩⟦⟧⦃⦄]", "", t), "ms": bool(cov[i]), "yamaguchi": yprint(off[i], off[i] + len(s["clean"]))} for i, (s, t) in enumerate(zip(YG, segs))]
WHY = {"old x0": "Yamaguchi's wording as quoted was not found in the e-text", "change not in note": "the change could not be matched word for word to the note",
       "tentative (perhaps)": "Stanley marks it as tentative", "low confidence": "the note is ambiguous", "Tib. observation only": "a remark on the Tibetan, no Sanskrit change stated",
       "quote not in OCR": "the note was not verified on the scan of the thesis"}
def why(r): return WHY.get(r.split(":")[0].strip(), r)
def st_note(x):
    q = f" Stanley's note: {x['quote']}" if x.get("quote") else ""
    if x["status"] == "applied":
        return f"{x['new']}] Stanley 1988 n. {x['note']} ({x.get('basis','')}), in the text; Yamaguchi prints {x['old']}.{q}"
    return f"Stanley 1988 n. {x['note']} proposes {x['new']} for Yamaguchi's {x['old']} ({x.get('basis','')}; not in the text: {why(x.get('why_not_applied',''))}).{q}"
def appnote(e):
    if e["type"] == "stanley": return " ".join(st_note(x) for x in e["stanley"])
    return appnote0(e) + "".join(" " + st_note(x) for x in e.get("stanley", []))
def appnote0(e):
    x = e["x"]
    if e["type"] == "dropped":
        it = e.get("italic", {})
        return f"No lacuna here (earlier taken as lacuna {e['id']}): Yamaguchi prints the stretch upright and the leaf has it. {it.get('basis','')}".strip()
    if e["type"] == "lacuna" and e.get("italic"):
        it = e["italic"]; base = appnote_lac(e)
        return base + f" Boundary from Yamaguchi's italics, checked on the print and the leaf ({it['decision']}): {it.get('basis','')}" + (f" The print reads: {it['print_text']}." if it.get("print_text") else "")
    return appnote_lac(e)
def appnote_lac(e):
    x = e["x"]
    if e["type"] == "lacuna":
        y = e["y"]; ya = y.get("yamaguchi", "")
        s = [f"Lacuna {e['id']} (MS {y['line'].replace('MAVT_', '')}, lost on the leaf, about {y.get('img_est_aks')} akṣaras on the image). "
             f"⟨{(' … '.join(pc.get('reconstruction','').strip() for pc in e['italic']['pieces']) if e.get('italic') and e['italic'].get('pieces') else x.get('reconstruction','').strip())}⟩ suppl. ({x.get('confidence','')}; {x.get('vs_yamaguchi','')} against Yamaguchi). Yamaguchi: {(' … '.join(pc.get('replace','') for pc in e['italic']['pieces']) if e.get('italic') and len(e['italic'].get('pieces') or []) > 1 else e.get('yamaguchi_text')) or ya or '(nothing)'}."]
        if x.get("tibetan"): s.append(f"Tib. {x['tibetan']}.")
        if x.get("quotation"): s.append(f"Quotation: {x['quotation']}.")
        for a in x.get("attestations") or []: s.append(f"Cf. {a.get('seg','')}: {a.get('shows','')}.")
        if x.get("rationale"): s.append(f"Note: {x['rationale']}")
        if x.get("repair_note"): s.append(f"Junction: {x['repair_note']}")
        for al in e.get("alts", []): s.append(f"Other exposure of the leaf ({al['y']['line'].replace('MAVT_', '')}, {al['id']}): ⟨{al['x'].get('reconstruction','').strip()}⟩ ({al['x'].get('confidence','')}).")
        return " ".join(s)
    s = [f"{x.get('proposed','').strip()}] {x.get('basis','')} ({x.get('type','')}, {x.get('confidence','')}); Yamaguchi: {x.get('yamaguchi','').strip()} (MS {x.get('line','').replace('MAVT_','')})."]
    if x.get("ms"): s.append(f"MS: {x['ms']}.")
    for al in e.get("alts", []): s.append(f"Other exposure ({al['x'].get('line','').replace('MAVT_','')}): {al['x'].get('proposed','').strip()}.")
    if x.get("tibetan"): s.append(f"Tib. {x['tibetan']}.")
    if x.get("rationale"): s.append(f"Note: {x['rationale']}")
    return " ".join(s)
exec(open(f"{H}/scripts/struct_note.py").read())
app = [{"n": e["n"], "type": e["type"], "id": e["id"], "seg": e["seg"], "src": e["src"], "yamaguchi_text": e["yamaguchi_text"], "note": appnote(e),
        "k": [bisect.bisect_left(LC, e["span"][0]), bisect.bisect_left(LC, e["span"][1])], "d": struct(e)} for e in notes]
KEEPN = {n: JF_KEEP_YG[k] for n, k in JF_KEEP}
for a in app:
    if a["type"] != "reading" or not (a["n"] in JF_TOUCHED or re.search(r"[\[\]()<>]|\.\.\.", a["d"].get("lem") or "")): continue
    d = a["d"]; lem0 = d.get("lem", "")
    if a["n"] in KEEPN:
        d["lem"] = a["yamaguchi_text"].strip(); d["kept_yamaguchi"] = KEEPN[a["n"]]; d["arg"] = KEEPN[a["n"]] + " " + (d.get("arg") or "")
        a["note"] = f"{d['lem']}] Yamaguchi, kept. {KEEPN[a['n']]} Agents' reading of the leaf: {lem0}. " + a["note"].split("] ", 1)[-1]
    else:
        d["lem"] = jf_clean_lem(lem0)
        if a["note"].startswith(lem0 + "]"): a["note"] = d["lem"] + a["note"][len(lem0):]
json.dump(ed, open(f"{OUT}/mavt_edition.json.tmp", "w"), ensure_ascii=False, indent=1); os.replace(f"{OUT}/mavt_edition.json.tmp", f"{OUT}/mavt_edition.json")
json.dump(app, open(f"{OUT}/apparatus.json.tmp", "w"), ensure_ascii=False, indent=1); os.replace(f"{OUT}/apparatus.json.tmp", f"{OUT}/apparatus.json")
with open(f"{OUT}/mavt_edition.txt.tmp", "w") as fo:
    fo.write("Sthiramati, Madhyāntavibhāgaṭīkā. Re-edition of the lacunae of NGMPP A 38/10 on the basis of Yamaguchi's text (1934).\n"
             "⟨ ⟩ = text lost on the leaf, supplied. [^n] = note. Segments marked [no MS] rest on Yamaguchi alone (leaf lost or not placed).\n\n")
    byseg = collections.defaultdict(list)
    for a in app: byseg[a["seg"]].append(a)
    for s in ed:
        fo.write(f"{s['segmentnr']}{'' if s['ms'] else ' [no MS]'}\t{s['text']}\n")
        for a in byseg.get(s["segmentnr"], []): fo.write(f"    [^{a['n']}] {a['note']}\n")
os.replace(f"{OUT}/mavt_edition.txt.tmp", f"{OUT}/mavt_edition.txt")
rep["segments"] = len(ed); rep["segments with MS"] = sum(s["ms"] for s in ed)
json.dump(dict(rep), open(f"{OUT}/report.json", "w"), indent=1); print(dict(rep))
