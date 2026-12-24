"""Small manuscript crops for the notes -> site/crops/*.jpg, edition/crops.json {n: [crop]}.
A lacuna: the broken edges around it (end of the line before, start of the line after).
Anything else: a window around the place in its line, the position estimated from the letters of the line."""
import json, os, bisect, collections, re, unicodedata
import edlib
LET = "a-zāīūṛṝḷḹṃḥṅñṭḍṇśṣ"
def letters(t): return re.sub(f"[^{LET}]", "", unicodedata.normalize("NFC", (t or "").lower()))
from PIL import Image
H = "~/data/mavt-emend"; MS = "/mnt2/data/sanskrit-manuscripts/madhyantavibhagatika"
OUT = f"{H}/site/crops"; os.makedirs(OUT, exist_ok=True)
A = json.load(open(f"{H}/edition/apparatus.json"))
LINES = sorted(json.load(open(f"{H}/full/lines.json")), key=lambda l: l["yg"][0])
SIDES = {json.loads(l)["side"]: json.loads(l) for l in open(f"{MS}/reedition/sides.jsonl")}
START = [l["yg"][0] for l in LINES]
IMG = {}
def img(side):
    if side not in IMG: IMG.clear(); IMG[side] = Image.open(f"{MS}/{SIDES[side]['image']}").convert("L")
    return IMG[side]
def band(side, row, x0, x1):
    """top/bottom of a row between x0 and x1, from the line cutter's quads"""
    ys = []
    for q in (L["quad"] for L in SIDES[side]["ocr"]["r14"]["lines"] if L["row"] == row):
        (ax, ay), (bx, by), (cx, cy), (dx, dy) = q
        if max(ax, bx) < x0 or min(ax, bx) > x1: continue
        for x in (max(x0, min(ax, bx)), min(x1, max(ax, bx))):
            t = (x - ax) / ((bx - ax) or 1); ys += [ay + t * (by - ay), dy + t * (cy - dy)]
    if not ys: return None
    h = max(ys) - min(ys); return min(ys) - 0.12 * h, max(ys) + 0.18 * h
import numpy as np
def refine(im, x0, x1, b):
    """cut at the gaps between lines: the lightest rows above and below the quad's centre, from the darkness profile of the window"""
    h = (b[1] - b[0]) / 1.3; c = (b[0] + b[1]) / 2
    lo, hi = int(max(0, c - 1.6 * h)), int(min(im.height, c + 1.6 * h))
    a = 255 - np.asarray(im.crop((x0, lo, x1, hi)), dtype=float); prof = a.mean(axis=1)
    k = max(3, int(h / 8)); prof = np.convolve(prof, np.ones(k) / k, mode="same")
    ci = int(c - lo)
    # strongest text row near the centre, then the gap rows on each side of it
    w0, w1 = max(0, ci - int(h * 0.3)), min(len(prof), ci + int(h * 0.3))
    if w1 <= w0: return int(max(0, b[0])), int(min(im.height, b[1]))
    pk = w0 + int(np.argmax(prof[w0:w1]))
    up = prof[max(0, pk - int(h * 0.85)):max(1, pk - int(h * 0.3))]
    dn = prof[min(len(prof) - 1, pk + int(h * 0.3)):min(len(prof), pk + int(h * 0.85))]
    g0 = max(0, pk - int(h * 0.85)) + int(np.argmin(up)) if len(up) else 0
    g1 = min(len(prof) - 1, pk + int(h * 0.3)) + int(np.argmin(dn)) if len(dn) else len(prof)
    if g1 - g0 > 1.35 * h or g1 - g0 < 0.6 * h: return int(max(0, c - 0.62 * h)), int(min(im.height, c + 0.62 * h))
    pad = int(h * 0.05)
    return int(max(0, lo + g0 - pad)), int(min(im.height, lo + g1 + pad))
def xs(l):
    p = [q for q in l["pieces"] if q.get("x1")]; return (min(q["x0"] for q in p), max(q["x1"] for q in p)) if p else None
done = {}
def crop(l, x0, x1, what):
    side, row = l["side"], l["row"]; im = img(side); W = im.width
    x0, x1 = int(max(0, x0)), int(min(W, x1))
    if x1 - x0 < 200: return None
    b = band(side, row, x0, x1)
    if not b: return None
    y0, y1 = refine(im, x0, x1, b)
    name = f"{side.replace('MAVT_', '')}_l{row}_{x0}.jpg"
    if name not in done:
        c = im.crop((x0, y0, x1, y1))
        if c.width > 1100: c = c.resize((1100, int(c.height * 1100 / c.width)))
        tmp = f"{OUT}/.{name}"; c.save(tmp, "JPEG", quality=72, optimize=True); os.replace(tmp, f"{OUT}/{name}")
        done[name] = 1
    return {"src": f"crops/{name}", "side": side.replace("MAVT_", ""), "line": row, "what": what, "left": x0 == 0, "right": x1 == W}
def at(k):
    """line containing letter k, x estimated by its share of the line's letters"""
    i = bisect.bisect_right(START, k) - 1
    if i < 0 or not (LINES[i]["yg"][0] <= k < LINES[i]["yg"][1]): return None, None
    l = LINES[i]; r = xs(l)
    if not r: return None, None
    p = sorted((q for q in l["pieces"] if q.get("x1")), key=lambda q: q["x0"]); tot = sum(q["x1"] - q["x0"] for q in p)
    f = (k - l["yg"][0]) / max(1, l["yg"][1] - l["yg"][0]) * tot
    for q in p:
        w = q["x1"] - q["x0"]
        if f <= w: return l, q["x0"] + f
        f -= w
    return l, r[1]
def ocr_x(l, text):
    """x of `text` in the line, from the OCR of its pieces"""
    q = letters(text)[:40]
    if len(q) < 6: return None
    best = None
    for p in l["pieces"]:
        if not p.get("x1"): continue
        o = letters(p.get("r14") or p.get("ft") or "")
        if not o: continue
        r = edlib.align(q, o, mode="HW", task="locations")
        if best is None or r["editDistance"] < best[0]: best = (r["editDistance"], p, r["locations"][0][0], len(o))
    if not best or best[0] > len(q) * 0.35: return None
    _, p, pos, n = best; return p["x0"] + pos / n * (p["x1"] - p["x0"])
def edges(k0, k1):
    """the line ending before the lost stretch and the line starting after it"""
    j = bisect.bisect_left(START, k1 - 2); nxt = LINES[j] if j < len(LINES) and LINES[j]["yg"][0] - k1 < 40 else None
    prv = LINES[j - 1] if j > 0 and k0 - LINES[j - 1]["yg"][1] < 40 and LINES[j - 1]["yg"][1] <= k0 + 5 else None
    return prv, nxt
CR = {}; cnt = collections.Counter()
for a in A:
    k0, k1 = a["k"]; out = []
    lost = a["type"] in ("lacuna", "dropped")
    l, x = at(k0) if not lost else (None, None)
    if lost:
        l, x = at(k0)
        if l and l["yg"][0] + 3 < k0 and k1 < l["yg"][1] - 3:   # inside a line (a hole), not at an edge
            out.append(crop(l, x - 250, x + 450, "place"))
        else:
            prv, nxt = edges(k0, k1)
            if prv and (r := xs(prv)): out.append(crop(prv, r[1] - 450, min(img(prv["side"]).width, r[1] + 350), "end"))
            if nxt and (r := xs(nxt)): out.append(crop(nxt, max(0, r[0] - 350), r[0] + 450, "start"))
    elif l:
        ox = ocr_x(l, a["d"].get("yg") or a["d"].get("lem") or ""); cnt["placed by OCR" if ox else "placed by proportion"] += 1
        x = ox if ox else x
        out.append(crop(l, x - 200, x + 500, "place"))
    out = [c for c in out if c]; cnt["with crops" if out else "no crop"] += 1; cnt[f"{a['type']} {'ok' if out else 'none'}"] += 1
    if out: CR[a["n"]] = out
json.dump(CR, open(f"{H}/edition/crops.json.tmp", "w"), indent=0); os.replace(f"{H}/edition/crops.json.tmp", f"{H}/edition/crops.json")
print(dict(cnt), len(done), "files")
