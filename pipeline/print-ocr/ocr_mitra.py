"""Yamaguchi 1934 pages with prod MITRA OCR (MoLE, mont-blanc via tunnel :17191). ocr_mitra.py PAGE... -> mitra/pNNN.json {html,expert}"""
import sys, os, json, base64, io, urllib.request, fitz
from PIL import Image
R = os.path.expanduser("~/data/mavt-yamaguchi"); OUT = f"{R}/ocr2026/mitra"; URLS = ["http://localhost:17300", "http://localhost:17301"]; DOC = f"{R}/pdf/yamaguchi1934.pdf"
def scale_to_fit(img, max_size=(3072, 2048), min_size=(1792, 28), grid=28):
    w, h = img.size; mx, mn = max_size[0] * max_size[1], min_size[0] * min_size[1]; s = 1.0
    if w * h > mx: s = (mx / (w * h)) ** 0.5
    elif w * h < mn: s = (mn / (w * h)) ** 0.5
    return img.resize((max(1, round(w * s / grid)) * grid, max(1, round(h * s / grid)) * grid), Image.Resampling.LANCZOS)
pages = list(map(int, sys.argv[1:])) or list(range(len(fitz.open(DOC))))
def run(pg):
    URL = URLS[pg % 2]
    f = f"{OUT}/p{pg:03d}.json"
    if os.path.exists(f): return
    try:
        p = fitz.open(DOC)[pg]; z = 2400 / max(p.rect.width, p.rect.height)
        img = Image.open(io.BytesIO(p.get_pixmap(matrix=fitz.Matrix(z, z)).tobytes("png"))).convert("RGB")
        buf = io.BytesIO(); scale_to_fit(img).save(buf, "PNG")
        body = {"model": "datalab-to/surya-ocr-2", "temperature": 0, "max_tokens": 6000, "messages": [{"role": "user", "content": [
            {"type": "image_url", "image_url": {"url": "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()}},
            {"type": "text", "text": "OCR this image to HTML. Each block is a div with data-label and data-bbox (x0 y0 x1 y1, normalized 0-1000)."}]}]}
        req = urllib.request.Request(URL + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=900) as r:
            exp = r.headers.get("x-mole-expert"); out = json.load(r)["choices"][0]["message"]["content"]
    except Exception as e: print(pg, "FAILED", str(e)[:200], flush=True); return
    tmp = f + ".tmp"; json.dump({"page": pg, "expert": exp, "html": out}, open(tmp, "w"), ensure_ascii=False, indent=1); os.replace(tmp, f)
    print(pg, exp, len(out), flush=True)

import concurrent.futures as cf
with cf.ThreadPoolExecutor(16) as ex: list(ex.map(run, pages))
