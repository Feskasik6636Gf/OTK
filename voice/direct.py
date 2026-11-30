"""Turn the plain script into a directed one: pauses, tempo and emphasis via engine tags.
Words of the script are never changed (verified by strip_tags())."""
import re

PROT = {"Mr.": "Mr§", "Dr.": "Dr§", "Mrs.": "Mrs§", "a.m.": "a§m§", "p.m.": "p§m§"}
SPLIT = re.compile(r'(?:(?<=[.!?])|(?<=[.!?]"))\s+(?=[A-Z0-9"“])')

# dramatic / emotional beats: slow delivery + longer pause after
SLOW = [
    "And you have absolutely no idea", "Remember the number 340", "most honest number",
    "It's a mirror", "isn't a punishment", "Check the numbers", "And you stand up",
    "And you watch your own number drop", "And you wait", "Then a small voice",
    "Young man", "Where's the building", "It's not much", "best thing you've ever seen",
    "I stopped looking", "tells you what people think", "The oldest trick",
    "Nobody listens", "Welcome", "Slowly,", "And you don't know", "here's the real question",
    "Nine hundred and sixty-two", "Seven hundred", "Four hundred", "One hundred", "Fifty",
    "And here's the problem", "It's a pair of eyes", "reputation is not the same as character",
    "Here's the part that sticks with you", "He just sits down",
    "I forgive him", "How dare you", "I thought you were better",
    "Not what's true", "None of them remember", "One eighty-seven",
]
FAST = ["hit like and subscribe"]
HEAD = re.compile(r"^(Day|Year|Month|Week|March)\b")

def words(s):
    return len(re.findall(r"[\w'’-]+", s))

def sentences(p):
    for k, v in PROT.items():
        p = p.replace(k, v)
    out = SPLIT.split(p)
    for k, v in PROT.items():
        out = [x.replace(v, k) for x in out]
    return [x.strip() for x in out if x.strip()]

def strip_tags(t):
    t = re.sub(r"\[/?(slow|fast|emphasis)\]|\[pause \d+ms\]", " ", t)
    return " ".join(t.split())

def bare_number(s):
    return re.fullmatch(r'["“]?\d+[.]?["”]?', s.strip()) is not None

def direct_paragraph(p, next_p=None):
    """-> (directed_text, gap_after_ms)"""
    sents = sentences(p)
    n = len(sents)
    w = words(p)
    # runs of >=3 bare numbers = a fast countdown
    fast_run = set()
    i = 0
    while i < n:
        j = i
        while j < n and bare_number(sents[j]):
            j += 1
        if j - i >= 3:
            fast_run.update(range(i, j))
        i = max(j, i + 1)
    parts, last_dramatic = [], False
    for k, s in enumerate(sents):
        w = words(s)
        slow = any(m in s for m in SLOW)
        fast = any(m in s for m in FAST)
        quoted = '"' in s or '“' in s
        short = w <= 3 and not quoted
        if k in fast_run:
            txt, pause = f"[fast]{s}[/fast]", 220
        elif short:
            txt, pause = f"[emphasis]{s}[/emphasis]", 650
        elif slow:
            txt, pause = f"[slow]{s}[/slow]", 800
        elif fast:
            txt, pause = f"[fast]{s}[/fast]", 0
        elif s.endswith("?"):
            txt, pause = s, 600
        elif s.startswith(('"', "“")):
            txt, pause = s, 450
        else:
            txt, pause = s, 400
        last_dramatic = (short or slow) and not quoted
        parts.append(txt)
        if k < n - 1 and pause:
            parts.append(f"[pause {pause}ms]")
    gap = 1300 if last_dramatic else 900
    if n == 1 and p.lstrip().startswith(('"', '“')) and w <= 6:
        gap = 650  # quick back-and-forth dialogue
    if next_p and HEAD.match(next_p):
        gap = max(gap, 1300)
    return " ".join(parts), gap

def load(path="voice/score.txt"):
    return [l.strip() for l in open(path, encoding="utf-8") if l.strip()]

def directed(path="voice/score.txt"):
    paras = load(path)
    out = []
    for i, p in enumerate(paras):
        t, g = direct_paragraph(p, paras[i + 1] if i + 1 < len(paras) else None)
        assert strip_tags(t) == " ".join(p.split()), f"text changed in paragraph {i+1}"
        out.append((t, g))
    return out

if __name__ == "__main__":
    import sys
    d = directed()
    for i, (t, g) in enumerate(d[:int(sys.argv[1]) if len(sys.argv) > 1 else 6]):
        print(f"--- {i+1} (gap {g}ms)\n{t}\n")
    print(len(d), "paragraphs, text verified identical")
