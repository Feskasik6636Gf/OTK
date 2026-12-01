"""Generate one part of the directed 'score' narration with the cloned Quentin voice.
usage: score_narrate.py PART NPARTS"""
import json, os, sys, time, wave, requests
sys.path.insert(0, os.path.dirname(__file__))
from direct import load

B = "http://127.0.0.1:3900"
REF = "voice/quentin_ref_8s.wav"
J = {"Content-Type": "application/json"}
part, nparts = int(sys.argv[1]), int(sys.argv[2])

def post(path, **kw):
    r = requests.post(B + path, timeout=kw.pop("timeout", 120), **kw)
    print(path, r.status_code, r.text[:160].replace("\n", " "), flush=True)
    return r

# contiguous slice with balanced length
paras = [(t, 800) for t in load('voice/miller.txt')]
total = sum(len(t) for t, _ in paras)
bounds, acc, k = [], 0, 1
for i, (t, _) in enumerate(paras):
    acc += len(t)
    if acc >= total * k / nparts and k < nparts:
        bounds.append(i + 1); k += 1
bounds = [0] + bounds + [len(paras)]
mine = paras[bounds[part]:bounds[part + 1]]
print(f"part {part}: paragraphs {bounds[part]+1}-{bounds[part+1]} ({len(mine)})", flush=True)

for repo in ("k2-fsa/OmniVoice", "Systran/faster-whisper-large-v3"):
    post("/models/install", headers=J, data=json.dumps({"repo_id": repo}))
    time.sleep(5)
    for _ in range(240):
        s = requests.get(B + "/models/install/status", timeout=30).json()
        if not any(j.get("state") in ("downloading", "queued", "installing", "verifying") for j in s.get("jobs", [])):
            break
        time.sleep(15)

with open(REF, "rb") as f:
    p = post("/profiles", data={"name": "Quentin", "kind": "clone"}, files={"ref_audio": f}).json()
pid = p["id"]
post(f"/profiles/{pid}/attestation", headers=J, data=json.dumps({"basis": "own_voice"}))

def gen(text):
    data = {"text": text, "language": "English", "profile_id": pid, "seed": "42",
            "effect_preset": "raw", "trim_engine_silence": "false"}
    def go():
        with open(REF, "rb") as f:
            return post("/generate", data=data, files={"ref_audio": f}, timeout=3000)
    r = go()
    if r.status_code == 403 and "model_licence_required" in r.text:  # owner-approved, non-commercial
        for m in r.json()["detail"]["models"]:
            post("/models/licenses/accept", headers=J, data=json.dumps(
                {"repo_id": m["repo_id"], "fingerprint": m["fingerprint"], "accepted": True}))
        r = go()
    r.raise_for_status()
    return r.content

os.makedirs("out/parts", exist_ok=True)
files = []
for i, (t, g) in enumerate(mine):
    for attempt in range(3):
        try:
            audio = gen(t); break
        except Exception as e:
            print("retry", i, e, flush=True)
            if attempt == 2: raise
    fn = f"out/parts/miller{part}_{i:03d}.wav"
    open(fn, "wb").write(audio)
    files.append((fn, g))
    print(f"[{i+1}/{len(mine)}] done", flush=True)

with wave.open(files[0][0]) as w0:
    params = w0.getparams()
with wave.open(f"out/miller_part{part}.wav", "wb") as out:
    out.setparams(params)
    for i, (fn, g) in enumerate(files):
        with wave.open(fn) as w:
            assert w.getframerate() == params.framerate and w.getnchannels() == params.nchannels
            out.writeframes(w.readframes(w.getnframes()))
        if i < len(files) - 1:
            out.writeframes(b"\x00" * (int(params.framerate * g / 1000) * params.sampwidth * params.nchannels))
print("part done")
