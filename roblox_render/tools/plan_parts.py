"""Balanced shot ranges by frame count.  python tools/plan_parts.py <slug> <jobs>"""
import json, re, sys
slug, N = sys.argv[1], int(sys.argv[2])
s = open(f"videos/{slug}/shots.py").read()
ws = [int(x) for x in re.findall(r"^\s+dict\(w=(\d+),", s, re.M)]
w = json.load(open(f"videos/{slug}/audio/words.json"))
end = w[-1]["end"] + 0.25
t = lambda k: 0 if k <= 0 else w[k]["start"]
F = lambda x: int(round(x * 30)) + 1
fr = []
for i, a in enumerate(ws):
    b = ws[i + 1] if i + 1 < len(ws) else None
    fr.append((i + 1, F(end if b is None else t(b)) - F(t(a))))
tot = sum(f for _, f in fr); target = tot / N
parts, cur, acc = [], [], 0
for i, f in fr:
    if cur and acc + f > target * 1.1 and len(parts) < N - 1:
        parts.append((cur[0], cur[-1])); cur = []; acc = 0
    cur.append(i); acc += f
parts.append((cur[0], cur[-1]))
print(json.dumps([f"{a}-{b}" for a, b in parts]))
