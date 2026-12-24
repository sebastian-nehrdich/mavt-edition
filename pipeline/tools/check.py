"""Check your results/<chunk>.json before you finish: joins, size, how much you changed.
usage: python3 tools/check.py [--full|--pilot-ocr] <chunk>"""
import json, re, sys, difflib
H = "~/data/mavt-emend"
LET = "a-zāīūṛṝḷḹṃḥṅñṭḍṇśṣ"
AKS = re.compile(r"(?:[kgcjṭḍtdpbṅñṇnmyrlvśṣsh]h?)*(?:ai|au|[aāiīuūṛṝḷḹeo])[ṃḥ]?|[kgcjṭḍtdpbṅñṇnmyrlvśṣsh]h?(?=$)")
let = lambda s: re.sub(f"[^{LET}]", "", (s or "").lower())
n = lambda s: len(AKS.findall(let(s)))
FULL = "--full" in sys.argv or "--pilot-ocr" in sys.argv; ch = [x for x in sys.argv[1:] if not x.startswith("--")][0]
P, R = ((f"{H}/full_pilot", f"{H}/results_pilot_ocr") if "--pilot-ocr" in sys.argv else (f"{H}/full", f"{H}/results_full")) if FULL else (H, f"{H}/results")
d = json.load(open(f"{P}/lacunae_blind.json")); lac = {x["id"]: x for x in (d["lacunae"] if isinstance(d, dict) else d)}
man = json.load(open(f"{P}/dossiers/manifest.json")) + ([] if FULL else json.load(open(f"{H}/dossiers_t/manifest.json")))
want = next(m["lacunae"] for m in man if m["chunk"] == ch)
r = json.load(open(f"{R}/{ch}.json"))
got = {x["id"]: x for x in r.get("lacunae", [])}
miss = [i for i in want if i not in got]
if miss: print("MISSING lacunae:", miss)
for i, a in got.items():
    t = lac[i]; rec = a.get("reconstruction", ""); yg = t["yamaguchi"]
    yw, rw = yg.split(), rec.split()
    warn = []
    if yw and rw and let(rw[0]) != let(yw[0]): warn.append(f"START differs from Yamaguchi's join piece `{yw[0]}` (you: `{rw[0]}`)")
    if yw and rw and let(rw[-1]) != let(yw[-1]): warn.append(f"END differs from Yamaguchi's join piece `{yw[-1]}` (you: `{rw[-1]}`)")
    est = t.get("img_est_aks"); k = n(rec)
    if est is not None and abs(k - int(est)) > 4: warn.append(f"SIZE {k} akṣaras vs image ~{est}")
    sim = difflib.SequenceMatcher(None, let(yg), let(rec)).ratio()
    print(f"{i}: {k} aks (image ~{est}, Yamaguchi {n(yg)}), letters same as Yamaguchi {sim:.0%}, you say '{a.get('vs_yamaguchi')}'")
    print(f"   …{t['before'][-20:]}‖ {rec} ‖{t['after'][:20]}…")
    for w in warn: print("   !", w)
print(f"{len(r.get('readings', []))} readings")
