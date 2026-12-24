"""Yamaguchi 1934 pages with gemini-4-argon, no thinking, italics marked. ocr_argon.py PAGE... (0-based pdf page)
-> argon/pNNN.json {page,text,usage}. One call per page, no retries."""
import sys, os, json, base64, urllib.request, fitz, concurrent.futures as cf
KEY = os.environ["GEMINI_API_KEY"]
R = os.path.expanduser("~/data/mavt-yamaguchi"); OUT = f"{R}/ocr2026/argon"
PROMPT = """This is a scanned page of Susumu Yamaguchi's 1934 edition of Sthiramati's Madhyāntavibhāgaṭīkā: Sanskrit in roman
transliteration in the old French-style system. Transcribe the PRINTED page exactly as printed, letter for letter, including misprints
(correct nothing, complete nothing, modernise nothing): ç (not ś), ṛi, ṁ, āi āu, ṅ ñ ṭ ḍ ṇ ṣ ḥ, apostrophe for avagraha.
ITALICS MATTER: the editor prints his own supplements in italic type, often starting or ending inside a word. Wrap every
stretch of italic type in <i>...</i>, with the boundary exactly at the letter where the type changes (e.g. sāmānyala<i>kṣaṇaṁ</i>).
Close and reopen the tag at line ends. Upright type gets no tag. Do the same in the footnotes.
Keep daṇḍas (| and ||, a short raised stroke is also |), hyphens and = at line ends, round and square brackets with their
contents, manuscript folio marks like (8, a), Tibetan folio marks like [Tib. 27, a], and the small dotted marks like (2..... and
.....2) that bound a footnoted stretch, written ^(2..... and ^(.....2) where they stand. Footnote reference numbers as ^(1).
The copy has a reader's pencil underlines and handwritten notes: IGNORE ALL HANDWRITING AND UNDERLINES.
Leave out the marginal line numbers 5, 10, 15. First line: the running head as printed. Then the main text, one output line per
printed line. Then a line === FOOTNOTES === and the footnotes as printed. Plain text, no markdown, no comments. Blank page: output nothing."""
DOC = f"{R}/pdf/yamaguchi1934.pdf"
def run(pg):
    f = f"{OUT}/p{pg:03d}.json"
    if os.path.exists(f): return 0
    p = fitz.open(DOC)[pg]; z = 2400 / max(p.rect.width, p.rect.height)
    png = p.get_pixmap(matrix=fitz.Matrix(z, z), colorspace=fitz.csGRAY).tobytes("png")
    body = {"contents": [{"role": "user", "parts": [{"inline_data": {"mime_type": "image/png", "data": base64.b64encode(png).decode()}}, {"text": PROMPT}]}],
            "generationConfig": {"temperature": 0, "thinkingConfig": {"thinkingBudget": 0}, "maxOutputTokens": 8192}}
    req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/gemini-4-argon:generateContent?key={KEY}",
                                 data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    try: r = json.load(urllib.request.urlopen(req, timeout=300))
    except Exception as e: print(pg, "FAILED", str(e)[:300], flush=True); return -1
    try: txt = "".join(x.get("text", "") for x in r["candidates"][0]["content"]["parts"])
    except Exception: print(pg, "NO TEXT", json.dumps(r.get("candidates", r))[:300], flush=True); txt = None
    tmp = f + ".tmp"; json.dump({"page": pg, "text": txt, "usage": r.get("usageMetadata", {})}, open(tmp, "w"), ensure_ascii=False, indent=1); os.replace(tmp, f)
    print(pg, r.get("usageMetadata", {}).get("candidatesTokenCount"), flush=True); return 1
pages = list(map(int, sys.argv[1:])) or list(range(len(fitz.open(DOC))))
with cf.ThreadPoolExecutor(8) as ex: list(ex.map(run, pages))
