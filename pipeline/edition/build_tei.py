"""TEI P5 of the edition -> site/tei/mavt-edition.tei.xml"""
import json, re, html
H = "~/data/mavt-emend"
ED = json.load(open(f"{H}/edition/mavt_edition.json")); APP = {a["n"]: a for a in json.load(open(f"{H}/edition/apparatus.json"))}
src = open(f"{H}/scripts/site_html.py").read(); exec(src[src.index("PRINC = ["):src.index("def page(")])
CH = [(1, "Lakṣaṇapariccheda", 0, 1308), (2, "Āvaraṇapariccheda", 1308, 2103), (3, "Tattvapariccheda", 2103, 3186), (4, "Pratipakṣabhāvanāpariccheda", 3186, 3904), (5, "Yānānuttaryapariccheda", 3904, len(ED))]
e = lambda s: html.escape(s, quote=False)
TYPE = {"lacuna": "lacuna", "reading": "reading", "stanley": "stanley", "dropped": "noLacuna"}
def conv(t):
    out = []; pos = 0
    for m in re.finditer(r"⟨|⟩|⟦|⟧|⦃|⦄|\[\^(\d+)\]", t):
        out.append(e(t[pos:m.start()])); g = m.group(0)
        if g == "⟨": out.append('<supplied reason="lost" resp="#agents">')
        elif g in "⟩⟧⦄": out.append("</supplied>" if g == "⟩" else "</seg>")
        elif g == "⟦": out.append('<seg type="reading" resp="#agents">')
        elif g == "⦃": out.append('<seg type="stanley" resp="#stanley">')
        else:
            n = int(m.group(1)); a = APP[n]
            out.append(f'<note type="{TYPE.get(a["type"], a["type"])}" n="{n}" xml:id="n{n}">{e(a["note"])}</note>')
        pos = m.end()
    out.append(e(t[pos:])); return "".join(out)
body = []
for ch, name, a, b in CH:
    body.append(f'<div type="chapter" n="{ch}"><head>{e(name)}</head>')
    for s in ED[a:b]:
        sid = s["segmentnr"].replace(":", "_")
        body.append(f'<p xml:id="{sid}" n="{e(s["segmentnr"])}"{"" if s["ms"] else " rend=\"noMS\""}>{conv(s["text"])}</p>')
    body.append("</div>")
princ = "".join(f"<p>{e(re.sub('<[^>]+>', '', p))}</p>" for p in PRINC)
tei = f"""<?xml version="1.0" encoding="UTF-8"?>
<TEI xmlns="http://www.tei-c.org/ns/1.0" xml:lang="sa-Latn">
<teiHeader><fileDesc><titleStmt><title>Sthiramati, Madhyāntavibhāgaṭīkā: a working edition</title>
<respStmt xml:id="agents"><resp>lacuna reconstructions, readings and checks prepared by</resp><name>AI agents (MITRA, DharmaMitra)</name></respStmt>
<respStmt xml:id="stanley"><resp>emendations from</resp><name>Richard Stanley, A Study of the Madhyāntavibhāga-bhāṣya-ṭīkā, PhD thesis, Australian National University 1988</name></respStmt></titleStmt>
<publicationStmt><p>Work in progress. Not reviewed by an editor. Made with MITRA (DharmaMitra).</p></publicationStmt>
<sourceDesc><bibl>Susumu Yamaguchi (ed.), Sthiramati: Madhyāntavibhāgaṭīkā. Exposition systématique du Yogācāravijñaptivāda, Nagoya: Librairie Hajinkaku 1934.</bibl>
<msDesc><msIdentifier><settlement>Kathmandu</settlement><repository>National Archives</repository><idno>5-233</idno><altIdentifier><idno>NGMPP A 38/10</idno></altIdentifier></msIdentifier></msDesc></sourceDesc></fileDesc>
<encodingDesc><editorialDecl>{princ}</editorialDecl></encodingDesc></teiHeader>
<text><body>{''.join(body)}</body></text></TEI>
"""
open(f"{H}/site/tei/mavt-edition.tei.xml", "w").write(tei)
from lxml import etree; etree.fromstring(tei.encode()); print("well-formed", len(tei))
