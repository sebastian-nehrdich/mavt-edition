import json, os, re, subprocess
H = "~/data/mavt-emend"; IX = f"{H}/index"
def grep(pattern, path, n, extra=()):
    """case-insensitive PCRE grep over a tsv; up to n lines"""
    r = subprocess.run(["grep", "-iP", "-m", str(n), *extra, pattern, path], capture_output=True, text=True, env={**os.environ, "LC_ALL": "C.UTF-8"})
    if r.returncode == 2: raise SystemExit("bad pattern: " + r.stderr.strip())
    return r.stdout.splitlines()
def loose(p):
    """IAST pattern that ignores spaces, hyphens and apostrophes between letters (for compounds and sandhi spacing)"""
    out = []
    for ch in p:
        out.append(re.escape(ch) if ch not in " " else "")
    return "[\\s\\-']?".join(c for c in out if c)
def snip(t, pat, w=160):
    m = re.search(pat, t, re.I)
    if not m or len(t) <= 2 * w: return t
    a = max(0, m.start() - w); return ("…" if a else "") + t[a:m.end() + w] + ("…" if m.end() + w < len(t) else "")
