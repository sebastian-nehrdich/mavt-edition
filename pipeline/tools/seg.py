"""Print segments by id: Sanskrit corpus (SA_...:n), Yamaguchi (SA_T06_sthmavtyg:n) or D4032 Tibetan (BO_T06_D4032:...).
usage: python3 tools/seg.py SA_T06_vmvkbh_u:23 [more ids] [--ctx 1]"""
import sys, re
H = "~/data/mavt-emend"
args = [a for a in sys.argv[1:] if not a.startswith("--")]; ctx = int(sys.argv[sys.argv.index("--ctx") + 1]) if "--ctx" in sys.argv else 0
if ctx: args = [a for a in args if a != str(ctx)]
want = {}
for a in args:
    m = re.match(r"(.+):(\d+)$", a)
    if m and ctx:
        for n in range(int(m.group(2)) - ctx, int(m.group(2)) + ctx + 1): want[f"{m.group(1)}:{n}"] = a
    else: want[a] = a
found = set()
for f in ("index/sa_corpus.tsv", "index/yamaguchi.tsv"):
    with open(f"{H}/{f}") as fh:
        for l in fh:
            k = l.split("\t", 1)[0]
            if k in want: print(f"{k}\t{l.split(chr(9), 1)[1].rstrip()}"); found.add(k)
bo = [a for a in want if a.startswith("BO_") and a not in found]
if bo:
    import json
    for s in json.load(open(f"{H}/index/d4032.json")):
        if s["seg"] in bo or s["seg"].split(":")[-1] in [b.split(":")[-1] for b in bo]: print(f"{s['seg']}\t{s.get('text') or s.get('bo')}"); found.add(s["seg"])
for a in want:
    if a not in found and not a.startswith("BO_"): print(f"{a}\tNOT FOUND")
