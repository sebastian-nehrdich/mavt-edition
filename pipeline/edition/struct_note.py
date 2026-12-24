# exec'd by build_edition.py: struct(e) -> the note as fields, for the site's note panel and apparatus
DEC = {"recut": "cut to Yamaguchi's italics", "trim": "narrowed to Yamaguchi's italics", "extend": "widened to Yamaguchi's italics",
       "shift": "moved to Yamaguchi's italics", "split": "split in two at Yamaguchi's italics", "not_lost": "the leaf preserves the text"}
TIBREF = re.compile(r"\s*\(((?:BO_|D ?4032|\d{3}[ab])[^()]*)\)\s*\.?\s*$")
def _tib(t):
    t = (t or "").strip()
    if not t: return None
    m = TIBREF.search(t)
    return {"text": t[:m.start()].strip() if m else t, "ref": m.group(1).strip() if m else ""}
def _st(x):
    d = {"n": x["note"], "status": x["status"], "new": x.get("new", ""), "old": x.get("old", ""), "basis": x.get("basis", ""), "quote": x.get("quote", ""), "spage": x.get("spage")}
    if x["status"] != "applied": d["why"] = why(x.get("why_not_applied", ""))
    return d
def _line(l): return (l or "").replace("MAVT_", "").replace("_l", " l")
def struct(e):
    x = e.get("x") or {}; d = {"kind": e["type"], "id": e["id"], "yg": e.get("yamaguchi_text", "")}
    if e.get("stanley"): d["stanley"] = [_st(s) for s in e["stanley"]]
    if e["type"] == "stanley":
        d["lem"] = " / ".join(s["new"] for s in d["stanley"]); d["yg"] = " / ".join(re.sub(r"[\[\]]", "", s["old"]) for s in d["stanley"]); return d
    it = e.get("italic") or {}
    if it:
        d["boundary"] = {"decision": it.get("decision"), "label": DEC.get(it.get("decision"), it.get("decision")), "basis": it.get("basis", ""), "print": it.get("print_text", "")}
    if e["type"] == "dropped":
        d["lem"] = d["yg"] = yprint(*e["span"]).strip(); d["ms"] = {"line": _line(e.get("y", {}).get("line")), "text": "The leaf preserves this stretch. Yamaguchi prints it upright."}
        d["earlier"] = {"rec": x.get("reconstruction", ""), "conf": x.get("confidence", "")}; d["ms_reading"] = it.get("ms_reading", "")
        return d
    if e["type"] == "lacuna":
        y = e.get("y", {})
        pcs = it.get("pieces") if it.get("pieces") else None
        d["lem"] = " … ".join(p.get("reconstruction", "").strip() for p in pcs) if pcs else x.get("reconstruction", "").strip()
        if pcs and len(pcs) > 1: d["yg"] = " … ".join(p.get("replace", "") for p in pcs)
        d.update(conf=x.get("confidence", ""), vs=x.get("vs_yamaguchi", ""), missed=bool(e.get("missed")),
                 ms={"line": _line(y.get("line")), "aks": y.get("img_est_aks") or x.get("aksaras"), "size": x.get("size", "")})
        if it.get("ms_reading"): d["ms_reading"] = it["ms_reading"]
    else:
        d.update(lem=x.get("proposed", "").strip(), conf=x.get("confidence", ""), basis=x.get("basis", ""), rtype=x.get("type", ""),
                 ms={"line": _line(x.get("line")), "text": x.get("ms", "")})
    d["tib"] = _tib(x.get("tibetan"))
    if x.get("quotation"): d["quotation"] = x["quotation"]
    d["par"] = [{"seg": a.get("seg", ""), "shows": a.get("shows", "")} for a in x.get("attestations") or []]
    if x.get("rationale"): d["arg"] = x["rationale"]
    if x.get("repair_note"): d["junction"] = x["repair_note"]
    alts = []
    for al in e.get("alts", []):
        ax = al.get("x", {}); alts.append({"line": _line(al.get("y", {}).get("line") or ax.get("line")), "id": al["id"],
                                          "text": (ax.get("reconstruction") or ax.get("proposed") or "").strip(), "conf": ax.get("confidence", "")})
    if alts: d["alts"] = alts
    return d
