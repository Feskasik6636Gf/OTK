"""Assemble a rendered video from its parts (runs on the GitHub runner, plain python + ffmpeg).
python tools/assemble.py <slug>
  1. concatenates out/<slug>_part_*.mp4 in frame order
  2. voice.mp3 -> audio/voice.wav, synthesised bed -> audio/music.wav, SFX cues + mix (tools/mix.py)
  3. one-word captions in Titan One (white, thin dark outline), fade out at the end
  4. out/<slug>_final.mp4 (1080x1920) and out/<slug>_phone.mp4 (720p, small)"""
import glob, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
slug = sys.argv[1]
vdir = os.path.join(ROOT, "videos", slug)
adir = os.path.join(vdir, "audio")
odir = os.path.join(ROOT, "out")
os.makedirs(odir, exist_ok=True)


def run(cmd, **kw):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    return subprocess.run(cmd, check=True, **kw)


def duration(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


# 1. parts -> one video
parts = sorted(glob.glob(os.path.join(odir, f"{slug}_part_*.mp4")),
               key=lambda p: int(re.search(r"_part_(\d+)_", p).group(1)))
print(len(parts), "parts")
lst = os.path.join(vdir, "parts.txt")
open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
joined = os.path.join(vdir, "joined.mp4")
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined])
print("joined", duration(joined), "s")

# 2. audio
voice_wav = os.path.join(adir, "voice.wav")
run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(adir, "voice.mp3"), "-ar", "48000", "-ac", "1", voice_wav])
vdur = duration(voice_wav)
ROOTS = dict(stomach=1.0, chains=0.89, wall=1.12, lava=1.19, gloves=1.33)
run([sys.executable, os.path.join(HERE, "synth_sfx.py"), "--music", os.path.join(adir, "music.wav"), f"{vdur + 0.5:.2f}", str(ROOTS.get(slug, 1.0))])
run([sys.executable, os.path.join(HERE, "mix.py"), "--video", slug, "--music-db", "-17", "--sfx-db", "-11"])
mix = os.path.join(adir, "mix.m4a")
dur = duration(mix)

# 3. captions
words = json.load(open(os.path.join(adir, "words.json"), encoding="utf-8"))
LAG = 0.03


def ts(t):
    cs = int(round(max(t, 0) * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Word,Titan One,104,&H00FFFFFF,&H00FFFFFF,&H00101010,&H78000000,0,0,0,0,100,100,1,0,1,6,2,5,20,20,20,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
lines = []
for i, w in enumerate(words):
    txt = re.sub(r"[^\w'$%]", "", w["word"]).upper()
    if not txt:
        continue
    s = 0.0 if i == 0 else w["start"] + LAG
    nxt = words[i + 1]["start"] + LAG if i + 1 < len(words) else w["end"] + 0.5
    e = min(nxt, w["end"] + 0.6)
    e = max(e, s + 0.12)
    lines.append(f"Dialogue: 0,{ts(s)},{ts(e)},Word,,0,0,0,,{{\\pos(540,1480)\\fscx86\\fscy86\\t(0,90,\\fscx100\\fscy100)}}{txt}")
ass = os.path.join(vdir, "captions.ass")
open(ass, "w", encoding="utf-8").write(head + "\n".join(lines) + "\n")

# 4. final encode
fonts = os.path.join(ROOT, "fonts")
fade = max(0.0, dur - 0.75)
vf = f"scale=1080:1920:flags=lanczos,ass={ass}:fontsdir={fonts},fade=t=out:st={fade:.2f}:d=0.7"
final = os.path.join(odir, f"{slug}_final.mp4")
run(["ffmpeg", "-v", "error", "-y", "-i", joined, "-i", mix, "-vf", vf, "-af", f"afade=t=out:st={fade:.2f}:d=0.7",
     "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
     "-t", f"{dur:.3f}", "-movflags", "+faststart", final])
phone = os.path.join(odir, f"{slug}_phone.mp4")
vbr = max(900, int(24 * 8 * 1024 / dur) - 160)
run(["ffmpeg", "-v", "error", "-y", "-i", final, "-vf", "scale=720:1280", "-c:v", "libx264", "-preset", "slow",
     "-b:v", f"{vbr}k", "-maxrate", f"{int(vbr * 1.2)}k", "-bufsize", f"{vbr * 2}k", "-c:a", "aac", "-b:a", "128k",
     "-movflags", "+faststart", phone])
print("done", final, f"{dur:.2f}s")
