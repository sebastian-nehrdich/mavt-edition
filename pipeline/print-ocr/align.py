"""Align Argon + MITRA OCR of Yamaguchi 1934 onto the base stream YL (mavt-emend build_full.py convention).
-> align.json: per page {pdf, ylo, yhi, cost_a, cost_m}, italic mask runs on YL, diff places (base vs argon vs mitra)."""
import json, re, os, glob, unicodedata, sys
import html as HT
import edlib
sys.argv = [sys.argv[0]]
exec(open(os.path.expanduser("~/data/mavt-emend/scripts/build_full.py")).read().split("def text_between")[0])  # YG, YL, YM, letters, EDMARK
D = os.path.expanduser("~/data/mavt-yamaguchi/ocr2026")
OLD = [("ṛi", "ṛ"), ("ṝi", "ṝ"), ("ḷi", "ḷ"), ("ç", "ś"), ("Ç", "Ś"), ("ṁ", "ṃ"), ("āi", "ai"), ("āu", "au"), ("Āi", "Ai"), ("Āu", "Au")]
def modern_flags(chars):   # chars: list of (ch, ital) -> same with old orthography modernised
    s = "".join(c for c, _ in chars); out = []; i = 0
    while i < len(s):
        for a, b in OLD:
            if s.startswith(a, i): out += [(x, chars[i][1]) for x in b]; i += len(a); break
        else: out.append(chars[i]); i += 1
    return out
def main_text(t):
    t = (t or "").split("=== FOOTNOTES ===")[0]; L = t.split("\n")
    if L and re.search(r"\(\s*\d+\s*\)|Madhyānta|MADHYĀNTA|Paricchedaḥ|parivartaḥ|\]", L[0]) and len(letters(L[0])) < 60: L = L[1:]
    return "\n".join(L)
def chars_of(t):
    t = unicodedata.normalize("NFC", t)
    t = re.sub(r"\^\(\s*(?:\d+\s*\.*|\.+\s*\d+)\s*\)?", "", t)                  # footnote marks and dotted stretch marks
    t = re.sub(r"[-=]\s*\n\s*", "", t)                 # line-end hyphens / =
    out, ital = [], False
    for m in re.finditer(r"</?i>|.", t, re.S):
        g = m.group()
        if g == "<i>": ital = True
        elif g == "</i>": ital = False
        else: out.append((g, ital))
    return out
def to_letters(chars):
    chars = modern_flags(chars); s = "".join(c for c, _ in chars)
    # drop editorial markers like build_full (spans replaced by blanks keep alignment simple)
    keep = [True] * len(s)
    for m in EDMARK.finditer(s):
        for k in range(m.start(), m.end()): keep[k] = False
    L, F, src = [], [], []
    for k, (c, it) in enumerate(chars):
        if not keep[k]: continue
        l = letters(c)
        if l: L.append(l); F.append(it); src.append(k)
    return "".join(L), F
def argon(pg):
    f = f"{D}/argon/p{pg:03d}.json"
    if not os.path.exists(f): return None
    return to_letters(chars_of(main_text(json.load(open(f))["text"])))
def mitra(pg):
    f = f"{D}/mitra/p{pg:03d}.json"
    if not os.path.exists(f): return None
    h = json.load(open(f))["html"]; parts = []
    for lab, b in re.findall(r'<div[^>]*data-label="([^"]*)"[^>]*>(.*?)</div>', h, re.S):
        if lab in ("Page-Header", "Page-Footer", "Footnote", "Image"): continue
        b = re.sub(r"<sup>.*?</sup>", "", b, flags=re.S); b = re.sub(r"<br\s*/?>", "\n", b); b = HT.unescape(re.sub(r"<[^>]+>", "", b))
        b = re.sub(r"\s\d{1,2}\s*$", "", b, flags=re.M)
        if re.fullmatch(r"\s*\d+\s*", b): continue
        parts.append(b)
    t = re.sub(r"-\s*\n\s*", "", "\n".join(parts))
    return to_letters([(c, False) for c in unicodedata.normalize("NFC", t)])[0]
PAGES = sorted(int(os.path.basename(f)[1:4]) for f in glob.glob(f"{D}/argon/p*.json"))
ITAL = bytearray(len(YL)); COVER = bytearray(len(YL)); pages = []; cur = 0; places = []
def path_map(q, lo, hi):
    r = edlib.align(q, YL[lo:hi], mode="NW", task="path"); cig = r["cigar"]; i = j = 0; m = [None] * len(q); ops = []
    for n, op in re.findall(r"(\d+)([=XID])", cig):
        n = int(n)
        for _ in range(n):
            if op in "=X": m[i] = lo + j; i += 1; j += 1
            elif op == "I": i += 1          # extra in query
            else: j += 1                    # extra in YL
    return m, r["editDistance"]
for pg in PAGES:
    A = argon(pg)
    if not A or len(A[0]) < 40: continue
    a, F = A
    lo = max(0, cur - 3000); hi = min(len(YL), cur + int(len(a) * 1.3) + 6000)
    r = edlib.align(a, YL[lo:hi], mode="HW", task="locations")
    s, e = r["locations"][0]; cost = r["editDistance"] / len(a)
    if cost > 0.3:   # lost the thread: search everywhere
        r2 = edlib.align(a, YL, mode="HW", task="locations"); s2, e2 = r2["locations"][0]
        if r2["editDistance"] / len(a) < cost: lo, hi, s, e, cost = 0, len(YL), s2, e2, r2["editDistance"] / len(a)
    ylo, yhi = lo + s, lo + e + 1
    if cost > 0.3: pages.append({"pdf": pg, "cost_a": round(cost, 3), "unplaced": True}); continue
    m, _ = path_map(a, ylo, yhi)
    for k, y in enumerate(m):
        if y is not None: COVER[y] = 1; ITAL[y] = ITAL[y] or F[k]
    rec = {"pdf": pg, "ylo": ylo, "yhi": yhi, "cost_a": round(cost, 3)}
    M = mitra(pg)
    if M and len(M) > 40:
        rm = edlib.align(M, YL[max(0, ylo - 400):yhi + 400], mode="HW", task="locations"); rec["cost_m"] = round(rm["editDistance"] / len(M), 3)
    pages.append(rec); cur = yhi
def runs(mask):
    out, s = [], None
    for i, v in enumerate(mask):
        if v and s is None: s = i
        if not v and s is not None: out.append([s, i]); s = None
    if s is not None: out.append([s, len(mask)])
    return out
R = runs(ITAL)
# merge italic runs separated by <= 2 non-letters-gap (word spaces are not letters, so gaps are only real upright letters)
json.dump({"pages": pages, "italic_runs": R, "covered": len(runs(COVER))}, open(f"{D}/align.json.tmp", "w")); os.replace(f"{D}/align.json.tmp", f"{D}/align.json")
print(len(pages), "pages", sum(1 for p in pages if p.get("unplaced")), "unplaced", len(R), "italic runs", sum(b - a for a, b in R), "italic letters of", len(YL))
