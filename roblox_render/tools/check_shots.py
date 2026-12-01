"""Offline sanity check for a videos/<slug>/shots.py: syntax, undefined names, shot tiling.  python tools/check_shots.py <slug>"""
import ast, builtins, json, re, sys
slug = sys.argv[1]
p = f"videos/{slug}/shots.py"
s = open(p).read(); tree = ast.parse(s)


def names_of(path):
    t = ast.parse(open(path).read()); out = set()
    for n in t.body:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)): out.add(n.name)
        elif isinstance(n, ast.Assign):
            for tg in n.targets:
                for x in ast.walk(tg):
                    if isinstance(x, ast.Name): out.add(x.id)
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            for a in n.names: out.add((a.asname or a.name).split('.')[0])
    return {x for x in out if not x.startswith('_')}


avail = set(dir(builtins)) | {"__file__", "_MATS", "_obj", "_smooth"}
for f in ["tools/shotkit.py", "rbx/core.py", "rbx/story.py", "rbx/kit2.py"]:
    avail |= names_of(f)
defined = set(avail)
for n in ast.walk(tree):
    if isinstance(n, (ast.FunctionDef, ast.ClassDef)): defined.add(n.name)
    if isinstance(n, ast.arg): defined.add(n.arg)
    if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)): defined.add(n.id)
    if isinstance(n, (ast.Import, ast.ImportFrom)):
        for a in n.names: defined.add((a.asname or a.name).split('.')[0])
miss = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id not in defined}
print("undefined:", sorted(miss))
w = json.load(open(f"videos/{slug}/audio/words.json"))
ws = [int(x) for x in re.findall(r"^\s+dict\(w=(\d+),", s, re.M)] or [int(x) for x in re.findall(r"^@S\(\d+, (\d+),", s, re.M)]
print(len(ws), "shots; monotonic:", ws == sorted(ws) and len(set(ws)) == len(ws), "last word", len(w) - 1, "max w", max(ws))
t = lambda k: 0 if k <= 0 else w[k]["start"]
end = w[-1]["end"] + 0.25
d = [(ws[i + 1] if i + 1 < len(ws) else None) for i in range(len(ws))]
short = [(i + 1, round((t(b) if b is not None else end) - t(a), 2)) for i, (a, b) in enumerate(zip(ws, d)) if (t(b) if b is not None else end) - t(a) < 0.5]
print("short shots:", short)
