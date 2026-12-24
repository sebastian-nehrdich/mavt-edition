"""Write site/index.html, sources.html, stats.html (reads site/data/meta.json, edition/report.json)."""
import json, os, datetime
H = "~/data/mavt-emend"; S = f"{H}/site"
CSS = open(f"{S}/akbh_style.css").read()
EXTRA = """
.sup{color:var(--em)}
.text .l,.text .r,.text .s{cursor:pointer;border-radius:2px}
.text .l{color:var(--em)}
.text .r{color:var(--em);border-bottom:1px solid var(--em)}
.text .s{color:var(--pri);border-bottom:1px solid var(--pri)}
.text .l:hover,.text .r:hover,.text .s:hover,.text .on{background:var(--sel)}
.text sup.n{font:600 10.5px "Noto Sans";color:var(--mute);cursor:pointer;padding:0 1px;vertical-align:super;line-height:0}
.text sup.n.m{color:var(--acc)}
.text .nm{color:#777}
.text .sg{scroll-margin-top:90px}
.text .sg:target{background:var(--sel)}
.rd{color:var(--em);border-bottom:1px solid var(--em)}
.st{color:var(--pri);border-bottom:1px solid var(--pri)}
.row .tx{font-family:"Noto Serif",Georgia,serif;font-size:18px;line-height:1.75;overflow-wrap:anywhere}
.row .sid{display:block;font:600 11px "Noto Sans";color:var(--mute)}
.row .ygp{grid-column:1/-1;font:15px/1.5 "Noto Serif",serif;color:var(--mute)}
.app .ent{display:inline}
.app .ent+.ent:before{content:"  ‖  ";color:var(--line);white-space:pre}
.app .lem.s{color:var(--pri)}
.panel .sec{border-top:1px solid var(--line);margin-top:14px;padding-top:10px}
.panel .sec>h4{font:600 12px "Noto Sans";letter-spacing:.04em;text-transform:uppercase;color:var(--acc);margin:0 0 6px}
.panel .q{font-family:"Noto Serif",serif;font-size:15px;line-height:1.5;overflow-wrap:anywhere}
.panel .bo{font-family:"Noto Serif Tibetan","Noto Serif",serif}
.panel .ref{font:12.5px "Noto Sans";color:var(--mute);margin-top:2px}
.panel .ref a{color:var(--acc)}
.panel ul.par{list-style:none;margin:0;padding:0}
.panel ul.par li{padding:6px 0;border-bottom:1px dashed var(--line);font-size:14px;line-height:1.45}
.panel ul.par li:last-child{border-bottom:none}
.panel ul.par a{font:600 12px "Noto Sans";color:var(--acc);display:block;overflow-wrap:anywhere}
.panel .stn{padding:6px 0 6px 10px;border-left:2px solid var(--pri);margin:6px 0;font-size:14px}
.panel .stn .q{font-size:14.5px}
.panel p{margin:4px 0;font-size:14.5px;line-height:1.55}
.panel .lab{font:600 12.5px "Noto Sans";color:var(--mute)}
.panel .hd a{color:var(--acc);font-weight:500}
.crop img{display:block;width:100%;border:1px solid var(--line);border-radius:4px}
.crop.zoom{overflow-x:auto}.crop.zoom img{width:auto;max-width:none}
@media(min-width:1001px){main{grid-template-columns:minmax(0,1fr) 470px}}
.legend{font:13px "Noto Sans";color:var(--mute);margin:6px 0 0}
.legend span{margin-right:14px}
"""
LEDE = ("<span class=\"rp\">Work in progress.</span> This edition is a pilot for a new kind of dynamic digital text that we might host on "
        "<a href=\"https://dharmamitra.org\">dharmamitra.org</a> in the future. It was made possible by the search and database system of dharmamitra.org, "
        "its multilingual parallel data and its text search. Every entry was prepared by AI agents, from the manuscript, the Tibetan translation and the "
        "work of earlier scholars, and no editor has checked them yet. Please verify a reading against the sources before you rely on it. "
        "The text is Yamaguchi's edition (1934). <span class=\"sup\">⟨Green text in angle brackets⟩</span> is our reconstruction of a lacuna of the manuscript, "
        "in place of Yamaguchi's supplement. <span class=\"rd\">Green underlined text</span> is a reading where the manuscript shows Yamaguchi's text to be wrong. "
        "<span class=\"st\">Violet</span> marks an emendation by Stanley (1988). Click a coloured passage or a note number for the evidence, with the manuscript image and links to every cited passage in DharmaNexus. Switch on the Tibetan column to read "
        "the Tibetan translation segment by segment. <a href=\"sources.html\">Sources</a> lists the base text and the witnesses with full references. "
        "<a href=\"stats.html\">What this edition contributes, in numbers</a>.")
PRINC = [
 "Base text. Yamaguchi's edition (1934), as transcribed from a scan of the print. The transcription was compared with two independent OCRs of the print (Gemini Argon and the MITRA OCR model) and checked on the printed page wherever they differ from it. His page numbers are given throughout. Each segment can show Yamaguchi's printed text beside ours.",
 "Manuscript. The palm-leaf manuscript of the National Archives, Kathmandu (no. 5-233), filmed by the Nepal-German Manuscript Preservation Project on reel A 38/10, read on the microfilm images. Two OCR models read every leaf, and the agents checked the leaf images at every place they discuss. Several leaves were filmed twice: the second exposure is cited in the note.",
 "Lacunae. Yamaguchi prints what he supplied in italics and what he read on the leaf in upright type. The extent of each lacuna follows his italics, checked letter by letter on the printed page and on the leaf. Where the leaf shows more or less than he does, the note says so.",
 "Reconstructions. For every lacuna the agents compared Yamaguchi's supplement with the Tibetan translation (Derge no. 4032), Vasubandhu's Bhāṣya, the kārikās and wordings attested elsewhere in the Sanskrit corpus (MITRA search), and kept his text unless the evidence pointed elsewhere. Each note gives the Tibetan, the attestations, Yamaguchi's supplement and the argument. A second round checked every junction with the surviving text and every cited attestation.",
 "Readings. Where both OCRs of the leaf read against Yamaguchi, the agents checked the leaf image and the Tibetan. Departures are marked in the text with the evidence in the note.",
 "Stanley. Richard Stanley's thesis (1988) emends Yamaguchi's text in his footnotes. An AI model extracted every emendation from a scan of the thesis, and a check confirmed that each change matches the wording of his note. 743 are in the text, marked violet, each with Stanley's note and Yamaguchi's printed reading. 145 notes that did not pass this check or that Stanley marks as tentative are given in the apparatus as proposals, and the text there is Yamaguchi's.",
 "Manuscript images. Each note shows a small crop of the microfilm at the place it discusses, by courtesy of the National Archives, Kathmandu (NAK 5-233, NGMPP A 38/10). The crops are cut automatically. For a lacuna they show the broken edge of the line before and the line after. For a reading the position in the line is estimated from the OCR and may be off by a few akṣaras.",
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
<details class="princ"><summary>Editorial principles</summary><ol>{''.join(f'<li>{p}</li>' for p in PRINC)}</ol></details>
<p class="legend"><span class="sup">⟨supplied⟩</span><span class="rd">reading of the manuscript</span><span class="st">Stanley 1988</span><span><sup style="color:var(--acc)">°</sup> no lacuna after all</span></p></header>
<div class="bar"><div class="in"><div class="tabs">{tabs}</div>
<div class="tog"><label><input type="checkbox" id="tbo"> Tibetan (D4032)</label><label><input type="checkbox" id="tyg"> Yamaguchi's print</label></div>
<a class="dl" href="etext/mavt-edition.txt">Plain text</a><a class="dl" href="tei/mavt-edition.tei.xml">TEI</a></div></div>
<main><div id="ed"><p class="empty">Loading…</p></div><aside class="panel" id="panel" aria-live="polite"><p class="empty">Click a coloured passage to see its note.</p></aside></main>"""
js = r"""<script>
const $=id=>document.getElementById(id);
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const KL={lacuna:'Lacuna',reading:'Reading of the manuscript',stanley:'Stanley 1988',dropped:'No lacuna'};
const VS={'same':'Yamaguchi\'s supplement kept','small changes':'small changes to Yamaguchi','rewritten':'rewritten against Yamaguchi'};
let D=null,CUR=0;
function dn(seg){seg=seg.split('..')[0].split('/')[0];const f=seg.split(':')[0];return `https://dharmamitra.org/db/${f.slice(0,2).toLowerCase()}/${f}/text?active_segment=${encodeURIComponent(seg)}`}
const SEGRE=/\b((?:SA|BO|ZH|PA)_[A-Za-z0-9_\-]+):([0-9A-Za-z_\-.]+?)(?=[\s,;)\]]|\.\s|\.$|$|<>)/g;
function link(s){return esc(s).replace(SEGRE,(m,f,r)=>`<a href="${dn(f+':'+r)}" target="_blank" rel="noopener">${m}</a>`)}
function tibref(r){let h=link(r);if(/BO_/.test(r))return h.replace(/(^|[\s,])(\d{1,3}[ab]-\d+)/g,(m,p,x)=>`${p}<a href="${dn('BO_T06_D4032:'+x)}" target="_blank" rel="noopener">${x}</a>`);
 return esc(r).replace(/(\d{1,3}[ab])[-.](\d+)/g,(m,f,l)=>`<a href="${dn('BO_T06_D4032:'+f+'-'+l)}" target="_blank" rel="noopener">${m}</a>`)}
function seg(s){let h='';const R=s.r;for(let i=0;i<R.length;i++){const [t,k,n]=R[i];
  if(k==='m'){h+=`<sup class="n m" data-n="${n}" title="note ${n}">°${n}</sup>`;continue}
  if(!k){h+=esc(t);continue}
  const first=!R.slice(0,i).some(r=>r[2]===n&&r[1]===k)&&isStart(s,n),last=!R.slice(i+1).some(r=>r[2]===n&&r[1]===k)&&isEnd(s,n);
  h+=`<span class="${k}" data-n="${n}">${k==='l'?(first?'⟨':'')+esc(t)+(last?'⟩':''):esc(t)}</span>`;
  if(n!=null&&!R.slice(i+1).some(r=>r[2]===n&&r[1]!=='m')&&isEnd(s,n))h+=`<sup class="n" data-n="${n}">${n}</sup>`}
 return h}
function render(){const bo=$('tbo').checked,yg=$('tyg').checked,syn=bo||yg;const pages=[];let pg=null;
 for(const s of D.segs){if(!pg||(s.p!=null&&s.p!==pg.p)){pg={p:s.p,segs:[],notes:[]};pages.push(pg)}pg.segs.push(s);
  for(const r of s.r)if(r[2]!=null&&!pg.notes.includes(r[2]))pg.notes.push(r[2])}
 const marks=seg;
 let h=`<div class="chead"><h2>${D.ch}. ${esc(D.name)}</h2><p>Yamaguchi pp. ${D.segs.find(s=>s.p)?.p??''}–${[...D.segs].reverse().find(s=>s.p)?.p??''}. ${Object.keys(D.notes).length} notes.</p></div>`;
 for(const p of pages){
  const body=syn?p.segs.map(s=>`<div class="row${bo?'':' nb'}"><div class="tx${s.ms?'':' nm'}" ><span class="sid">${esc(s.id)}${s.ms?'':' (no manuscript)'}</span><span class="sg" id="${esc(s.id)}">${marks(s)}</span></div>${bo?`<div class="bo">${s.bo.map(x=>`<span class="w"><a href="${dn(x.ref.split('..')[0])}" target="_blank" rel="noopener">${esc(x.ref)}</a></span>${esc(x.text)}`).join(' ')}</div>`:''}${yg&&s.y.trim()!==s.pl.trim()?`<div class="ygp">Yamaguchi: ${esc(s.y)}</div>`:''}</div>`).join('')
   :`<div class="text">${p.segs.map(s=>`<span class="sg${s.ms?'':' nm'}" id="${esc(s.id)}" title="${esc(s.id)}${s.ms?'':' (no manuscript)'}">${marks(s)}</span>`).join(' ')}</div>`;
  h+=`<section class="page" id="p${p.p}"><div class="pno">${p.p??''}</div><div>${body}</div>${p.notes.length?`<div class="app">${p.notes.map(appEnt).join('')}</div>`:''}</section>`}
 $('ed').innerHTML=h;}
function isStart(s,n){const i=D.segs.indexOf(s);for(let j=i-1;j>=Math.max(0,i-40);j--)if(D.segs[j].r.some(r=>r[2]===n&&r[1]!=='m'))return false;return true}
function isEnd(s,n){// true if no later segment carries a run of note n
 const i=D.segs.indexOf(s);for(let j=i+1;j<Math.min(D.segs.length,i+40);j++)if(D.segs[j].r.some(r=>r[2]===n&&r[1]!=='m'))return false;return true}
function appEnt(n){const a=D.notes[n];if(!a)return'';
 const L=a.kind==='lacuna'?`⟨${esc(a.lem)}⟩`:esc(a.lem);
 const who=a.kind==='lacuna'?`suppl.${a.conf?' ('+esc(a.conf)+')':''}`:a.kind==='reading'?`MS${a.basis&&a.basis!=='manuscript'?', '+esc(a.basis):''}`:a.kind==='stanley'?`St ${a.stanley.map(x=>x.status==='applied'?'n. '+x.n:'n. '+x.n+' (proposal)').join(', ')}`:'leaf';
 const yg=a.kind==='dropped'?`<span class="sig">no lacuna</span>`:(a.yg&&a.yg!==a.lem?`; <span class="rdg">${esc(a.yg)}</span> <span class="sig">Yg</span>`:'');
 return `<span class="ent" data-n="${n}"><b class="n">${n}</b> <span class="lem${a.kind==='stanley'?' s':''}">${L}</span> ] <span class="sig">${who}</span> ${yg}</span>`}
function crop(c){const w=c.what==='end'?'end of the line':c.what==='start'?'start of the line':'the place in the line (position estimated)';
 return `<figure class="crop" title="Click to enlarge"><img loading="lazy" src="${esc(c.src)}" alt="Manuscript ${esc(c.side)}, line ${c.line}"><figcaption>MS ${esc(c.side)}, line ${c.line}: ${w}</figcaption></figure>`}
function sec(t,h){return h?`<div class="sec"><h4>${t}</h4>${h}</div>`:''}
function stn(x){return `<div class="stn"><span class="lab">n. ${esc(x.n)}${x.spage?', p. '+esc(x.spage):''}${x.status==='applied'?', in the text':', proposal, not in the text'}</span><div class="q">${esc(x.new)} <span class="lab">for Yamaguchi's</span> <del>${esc(x.old)}</del></div>${x.basis?`<p><span class="lab">Basis:</span> ${esc(x.basis)}</p>`:''}${x.why?`<p><span class="lab">Not adopted:</span> ${esc(x.why)}.</p>`:''}${x.quote?`<p class="mute">“${esc(x.quote)}”</p>`:''}</div>`}
function show(n){const a=D.notes[n];if(!a)return;
 document.querySelectorAll('.text .on,.tx .on').forEach(x=>x.classList.remove('on'));document.querySelectorAll(`[data-n="${n}"]`).forEach(x=>{if(!x.closest('.app'))x.classList.add('on')});
 const tags=[`<span class="tag">${KL[a.kind]}</span>`];if(a.conf)tags.push(`<span class="tag c-${esc(a.conf)}">${esc(a.conf)}</span>`);if(a.vs)tags.push(`<span class="tag">${esc(VS[a.vs]||a.vs)}</span>`);if(a.missed)tags.push('<span class="tag">missed in the first pass</span>');if(a.rtype)tags.push(`<span class="tag">${esc(a.rtype)}</span>`);tags.push(`<span class="tag">${esc(a.id)}</span>`);
 const lem=a.kind==='dropped'?`<div class="lemma" style="color:var(--ink)">${esc(a.lem)}</div><p class="mute">Earlier taken as a lacuna and supplied as ⟨${esc(a.earlier?.rec||'')}⟩. The text is Yamaguchi's.</p>`
   :`<div class="lemma"${a.kind==='stanley'?' style="color:var(--pri)"':''}>${a.kind==='lacuna'?'⟨'+esc(a.lem)+'⟩':esc(a.lem)}</div>${a.yg&&a.yg!==a.lem?`<div class="prr"><del>${esc(a.yg)}</del> <span class="lab">Yamaguchi${a.kind==='lacuna'?"'s supplement":''}</span></div>`:a.kind==='lacuna'?'<div class="prr"><span class="lab">Same as Yamaguchi\'s supplement</span></div>':''}`;
 const ms=a.ms?`<p class="q" style="font-size:14.5px">${a.kind==='lacuna'?`Lost on the leaf${a.ms.aks?', about '+esc(a.ms.aks)+' akṣaras':''}.`:esc(a.ms.text||'')}</p>${a.ms.size?`<p class="mute">Size: ${esc(a.ms.size)}</p>`:''}${a.ms_reading?`<p><span class="lab">The leaf reads:</span> ${esc(a.ms_reading)}</p>`:''}`:'';
 const tib=a.tib?`<div class="q bo">${esc(a.tib.text)}</div>${a.tib.ref?`<div class="ref">${tibref(a.tib.ref)}</div>`:''}`:'';
 const par=(a.par||[]).length?`<ul class="par">${a.par.map(p=>`<li>${/(SA|BO|ZH|PA)_/.test(p.seg)?link(p.seg).replace(/&lt;&gt;/g,' ↔ '):`<span class="lab">${esc(p.seg)}</span>`}<div>${esc(p.shows)}</div></li>`).join('')}</ul>`:'';
 const bd=a.boundary?`<p><b>${esc(a.boundary.label)}.</b> ${esc(a.boundary.basis)}</p>${a.boundary.print?`<p><span class="lab">The print reads:</span> <span class="q">${esc(a.boundary.print)}</span></p>`:''}`:'';
 const alts=(a.alts||[]).map(x=>`<p><span class="lab">${esc(x.line)} (${esc(x.id)})</span> <span class="q">${esc(x.text)}</span>${x.conf?' <span class="lab">'+esc(x.conf)+'</span>':''}</p>`).join('');
 $('panel').innerHTML=`<button class="close" type="button" aria-label="Close">×</button><h3 class="hd">Note ${n}, Yamaguchi p. ${esc(a.p??'')}${a.ms&&a.ms.line?`, MS ${esc(a.ms.line)}`:''}</h3>
 <div class="ref"><a href="${dn(a.seg)}" target="_blank" rel="noopener">${esc(a.seg)}</a> in DharmaNexus</div>
 <div class="unrev">Review pending. This note was prepared by AI agents and has not yet been checked by an editor.</div>
 ${lem}<div class="tags">${tags.join('')}</div>
 ${(a.crops||[]).map(crop).join('')}
 ${sec('Manuscript',ms)}${sec('Tibetan (Derge 4032)',tib)}${a.quotation?sec('Quotation',`<p>${link(a.quotation)}</p>`):''}${sec('Attested wordings',par)}
 ${a.arg?sec('Argument',`<p>${link(a.arg)}</p>`):''}${a.junction?sec('Junction with the surviving text',`<p>${link(a.junction)}</p>`):''}
 ${sec('Extent of the lacuna',bd)}${sec('Other exposure of the leaf',alts)}${(a.stanley||[]).length?sec('Stanley 1988',a.stanley.map(stn).join('')):''}`;
 $('panel').classList.add('open');$('panel').scrollTop=0;history.replaceState(null,'',`#n${n}`);}
async function load(ch,then){CUR=ch;document.querySelectorAll('.tabs button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.ch==ch));
 D=await (await fetch(`data/ch${ch}.json?v=DV_`)).json();render();if(then)then();else history.replaceState(null,'','#ch'+ch);}
document.querySelector('.tabs').onclick=e=>{const b=e.target.closest('button');if(b)load(b.dataset.ch)};
$('tbo').onchange=render;$('tyg').onchange=render;
document.addEventListener('click',e=>{const c=e.target.closest('.close');if(c){$('panel').classList.remove('open');return}
 const f=e.target.closest('figure.crop');if(f){f.classList.toggle('zoom');return}
 const t=e.target.closest('[data-n]');if(t&&(t.closest('#ed'))){show(t.dataset.n);if(t.closest('.app')){const x=document.querySelector(`#ed .text [data-n="${t.dataset.n}"],#ed .tx [data-n="${t.dataset.n}"]`);x&&x.scrollIntoView({block:'center'})}}});
const m=location.hash.match(/^#n(\d+)/);
if(m){const n=+m[1];const ch=(META_CH.find(c=>n>=c.a&&n<=c.b)||{ch:1}).ch;load(ch,()=>{show(n);const x=document.querySelector(`#ed [data-n="${n}"]`);x&&x.scrollIntoView({block:'center'})})}
else load((location.hash.match(/ch(\d)/)||[0,1])[1]);
</script>""".replace("DV_", datetime.datetime.now().strftime("%Y%m%d%H%M")).replace("META_CH", json.dumps([{"ch": c["ch"], "a": c.get("n0", 0), "b": c.get("n1", 0)} for c in meta["chapters"]]))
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
