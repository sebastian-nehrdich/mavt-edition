"""Write site/index.html, sources.html, stats.html (reads site/data/meta.json, edition/report.json)."""
import json, os, datetime
H = "~/data/mavt-emend"; S = f"{H}/site"
CSS = open(f"{S}/akbh_style.css").read()
EXTRA = """
.seg{padding:5px 0;border-bottom:1px dashed var(--line);display:grid;grid-template-columns:minmax(0,1.4fr) minmax(0,1fr);gap:0 18px}
.seg.nb{grid-template-columns:minmax(0,1fr)}
.seg .sid{font:600 11px "Noto Sans";color:var(--mute);display:block}
.seg .tx{font-family:"Noto Serif",Georgia,serif;font-size:18px;line-height:1.75;overflow-wrap:anywhere}
.seg .bo{font-family:"Noto Serif Tibetan","Noto Serif",serif;font-size:15px;line-height:1.6;color:#333;overflow-wrap:anywhere}
.seg .yg{grid-column:1/-1;font:15px/1.5 "Noto Serif",serif;color:var(--mute);margin-top:2px}
.seg.nm .tx{color:#555}
.sup{color:var(--em)}
.rd{color:var(--em);border-bottom:1px solid var(--em)}
.st{color:var(--pri);border-bottom:1px solid var(--pri)}
sup.fn a{font:600 11px "Noto Sans";color:var(--acc);text-decoration:none;padding:0 1px;cursor:pointer}
sup.fn a.on{background:var(--sel)}
.panel .nt{font-size:14.5px;line-height:1.55;white-space:pre-wrap;overflow-wrap:anywhere}
.panel .tag{display:inline-block;font:600 12px "Noto Sans";color:#fff;background:var(--acc);border-radius:10px;padding:1px 8px;margin-bottom:6px}
.pmark{font:600 12px "Noto Sans";color:var(--mute);margin:14px 0 2px}
"""
LEDE = ("<span class=\"rp\">Work in progress.</span> This edition is a pilot for a new kind of dynamic digital text that we might host on "
        "<a href=\"https://dharmamitra.org\">dharmamitra.org</a> in the future. It was made possible by the search and database system of dharmamitra.org, "
        "its multilingual parallel data and its text search. Every entry was prepared by AI agents, from the manuscript, the Tibetan translation and the "
        "work of earlier scholars, and no editor has checked them yet. Please verify a reading against the sources before you rely on it. "
        "The text is Yamaguchi's edition (1934). <span class=\"sup\">⟨Green text in angle brackets⟩</span> is our reconstruction of a lacuna of the manuscript, "
        "in place of Yamaguchi's supplement. <span class=\"rd\">Green underlined text</span> is a reading where the manuscript shows Yamaguchi's text to be wrong. "
        "<span class=\"st\">Violet</span> marks an emendation by Stanley (1988). Click a note number for the evidence. Switch on the Tibetan column to read "
        "the Tibetan translation segment by segment. <a href=\"sources.html\">Sources</a> lists the base text and the witnesses with full references. "
        "<a href=\"stats.html\">What this edition contributes, in numbers</a>.")
PRINC = [
 "Base text. Yamaguchi's edition (1934), as transcribed from a scan of the print. The transcription was compared with two independent OCRs of the print (Gemini Argon and the MITRA OCR model) and checked on the printed page wherever they differ from it. His page numbers are given throughout. Each segment can show Yamaguchi's printed text beside ours.",
 "Manuscript. The palm-leaf manuscript of the National Archives, Kathmandu (no. 5-233), filmed by the Nepal-German Manuscript Preservation Project on reel A 38/10, read on the microfilm images. Two OCR models read every leaf, and the agents checked the leaf images at every place they discuss. Several leaves were filmed twice: the second exposure is cited in the note.",
 "Lacunae. Yamaguchi prints what he supplied in italics and what he read on the leaf in upright type. The extent of each lacuna follows his italics, checked letter by letter on the printed page and on the leaf. Where the leaf shows more or less than he does, the note says so.",
 "Reconstructions. For every lacuna the agents compared Yamaguchi's supplement with the Tibetan translation (Derge no. 4032), Vasubandhu's Bhāṣya, the kārikās and wordings attested elsewhere in the Sanskrit corpus (MITRA search), and kept his text unless the evidence pointed elsewhere. Each note gives the Tibetan, the attestations, Yamaguchi's supplement and the argument. A second round checked every junction with the surviving text and every cited attestation.",
 "Readings. Where both OCRs of the leaf read against Yamaguchi, the agents checked the leaf image and the Tibetan. Departures are marked in the text with the evidence in the note.",
 "Stanley. Richard Stanley's thesis (1988) emends Yamaguchi's text in his footnotes. An AI model extracted every emendation from a scan of the thesis, and a check confirmed that each change matches the wording of his note. 743 are in the text, marked violet, each with Stanley's note and Yamaguchi's printed reading. 145 notes that did not pass this check or that Stanley marks as tentative are given in the apparatus as proposals, and the text there is Yamaguchi's.",
 "Tibetan column. Derge Tengyur no. 4032 in Esukhia's digital edition as held in the DharmaNexus corpus, linked to the Sanskrit segment by segment by automatic alignment (MITRA-parallel).",
]
def page(title, body, js=""):
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Noto+Sans:wght@400;500;600&family=Noto+Serif:ital@0;1&family=Noto+Serif+Tibetan&display=swap" rel="stylesheet">
<style>{CSS}{EXTRA}</style></head><body>
<div class="appbar"><img src="img/dm-logo-flat.png" alt="DharmaMitra"></div>
{body}
<footer class="foot"><p>Made with MITRA (DharmaMitra). Text and apparatus: work in progress, not reviewed by an editor.</p></footer>
{js}</body></html>"""
meta = json.load(open(f"{S}/data/meta.json"))
tabs = "".join(f'<button data-ch="{c["ch"]}" aria-pressed="false">{c["ch"]}</button>' for c in meta["chapters"])
body = f"""<header class="top"><h1>Sthiramati, Madhyāntavibhāgaṭīkā</h1>
<p class="lede">{LEDE}</p>
<details class="princ"><summary>Editorial principles</summary><ol>{''.join(f'<li>{p}</li>' for p in PRINC)}</ol></details></header>
<div class="bar"><div class="in"><div class="tabs">{tabs}</div>
<div class="tog"><label><input type="checkbox" id="tbo"> Tibetan</label><label><input type="checkbox" id="tyg"> Yamaguchi's print</label></div>
<a class="dl" href="etext/mavt-edition.txt">Plain text</a><a class="dl" href="tei/mavt-edition.tei.xml">TEI</a></div></div>
<main><div id="txt"></div><aside class="panel" id="panel"><h3>Note</h3><p class="mute">Click a note number in the text.</p></aside></main>"""
js = r"""<script>
const esc=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const LAB={lacuna:'Lacuna',reading:'Reading',stanley:'Stanley 1988',dropped:'No lacuna'};
let D=null;
function fmt(t){t=esc(t);
 t=t.replace(/⟨/g,'<span class="sup">⟨').replace(/⟩/g,'⟩</span>').replace(/⟦/g,'<span class="rd">').replace(/⟧/g,'</span>').replace(/⦃/g,'<span class="st">').replace(/⦄/g,'</span>');
 return t.replace(/\[\^(\d+)\]/g,(m,n)=>`<sup class="fn"><a data-n="${n}" href="#n${n}" id="r${n}">${n}</a></sup>`);}
function render(){const bo=document.getElementById('tbo').checked,yg=document.getElementById('tyg').checked;let h=`<div class="chead"><h2>${D.ch}. ${esc(D.name)}</h2></div>`,lp=null;
 for(const s of D.segs){if(s.p!==lp&&s.p!=null){h+=`<div class="pmark">Yamaguchi p. ${s.p}</div>`;lp=s.p}
  const b=bo?`<div class="bo">${s.bo.map(x=>`<span class="sid">${esc(x.ref)}</span>${esc(x.text)}`).join(' ')}</div>`:'';
  const y=yg&&s.y!==s.t.replace(/\[\^\d+\]|[⟨⟩⟦⟧⦃⦄]/g,'')?`<div class="yg">Yamaguchi: ${esc(s.y)}</div>`:'';
  h+=`<div class="seg${bo?'':' nb'}${s.ms?'':' nm'}" id="${s.id}"><div><span class="sid">${s.id}${s.ms?'':' (no manuscript)'}</span><span class="tx">${fmt(s.t)}</span></div>${b}${y}</div>`;}
 document.getElementById('txt').innerHTML=h;}
function show(n){const a=D.notes[n];if(!a)return;document.querySelectorAll('sup.fn a.on').forEach(x=>x.classList.remove('on'));const r=document.getElementById('r'+n);if(r)r.classList.add('on');
 const p=document.getElementById('panel');p.classList.add('open');p.innerHTML=`<h3>Note ${n}</h3><span class="tag">${LAB[a.type]||a.type}</span> <span class="mute">${esc(a.id)}</span><div class="nt">${esc(a.note)}</div><p><a href="#" onclick="document.getElementById('panel').classList.remove('open');return false">close</a></p>`;}
async function load(ch){document.querySelectorAll('.tabs button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.ch==ch));
 D=await (await fetch(`data/ch${ch}.json?v=DV_`)).json();render();history.replaceState(null,'','#ch'+ch);}
document.querySelector('.tabs').onclick=e=>{const b=e.target.closest('button');if(b)load(b.dataset.ch)};
document.getElementById('tbo').onchange=render;document.getElementById('tyg').onchange=render;
document.getElementById('txt').onclick=e=>{const a=e.target.closest('sup.fn a');if(a){e.preventDefault();show(a.dataset.n)}};
load((location.hash.match(/ch(\d)/)||[0,1])[1]);
</script>""".replace("DV_", datetime.datetime.now().strftime("%Y%m%d%H%M"))
open(f"{S}/index.html", "w").write(page("Madhyāntavibhāgaṭīkā: a working edition", body, js))
# sources
src = """<header class="top"><h1>Sources</h1><ol class="lede">
<li>Base text. Susumu Yamaguchi (ed.), <i>Sthiramati: Madhyāntavibhāgaṭīkā. Exposition systématique du Yogācāravijñaptivāda</i>, Nagoya: Librairie Hajinkaku 1934, with his corrections (pp. 273 to 277).</li>
<li>Manuscript. Madhyāntavibhāgaṭīkā, palm leaf, National Archives, Kathmandu, no. 5-233, microfilm of the Nepal-German Manuscript Preservation Project, reel A 38/10 (catalogued as Madhyāntavibhāgakārikā).</li>
<li>Stanley. Richard Stanley, <i>A Study of the Madhyāntavibhāga-bhāṣya-ṭīkā</i>, PhD thesis, Australian National University 1988.</li>
<li>Tibetan. Dbus dang mtha' rnam par 'byed pa'i 'grel bshad, Derge Tengyur no. 4032, in Esukhia's digital edition of the Derge Tengyur as held in the DharmaNexus corpus (BO_T06_D4032).</li>
<li>Bhāṣya and kārikā. Vasubandhu's Madhyāntavibhāgabhāṣya and the Madhyāntavibhāgakārikā, in the DharmaNexus Sanskrit corpus (SA_T06_vmvkbh_u, SA_T06_bsa010_u).</li>
<li>Parallel wordings. The Sanskrit corpus of DharmaNexus, searched with MITRA. Each attestation is cited by its segment number.</li>
</ol></header>"""
open(f"{S}/sources.html", "w").write(page("Sources", src))
rep = json.load(open(f"{H}/edition/report.json")); st = json.load(open(f"{H}/edition/stats.json"))
rows = "".join(f"<tr><td>{k}</td><td style='text-align:right'>{v}</td></tr>" for k, v in st["rows"])
cr = "".join(f"<tr><td>{c['ch']}. {c['name']}</td><td style='text-align:right'>{c['counts'].get('lacuna',0)}</td><td style='text-align:right'>{c['counts'].get('reading',0)}</td><td style='text-align:right'>{c['counts'].get('stanley_all',0)}</td></tr>" for c in meta["chapters"])
stats = f"""<header class="top"><h1>What this edition contributes, in numbers</h1>
<table class="lede"><tbody>{rows}</tbody></table>
<h2 style="font:500 22px 'Noto Sans';margin-top:24px">Notes by chapter</h2>
<table class="lede"><thead><tr><th style='text-align:left'>Chapter</th><th>Lacunae</th><th>Readings</th><th>Stanley notes</th></tr></thead><tbody>{cr}</tbody></table></header>"""
open(f"{S}/stats.html", "w").write(page("In numbers", stats))
print("ok")
