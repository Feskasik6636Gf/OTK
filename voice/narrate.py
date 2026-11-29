"""Narrate voice/animals.txt with the cloned 'Quentin' voice (no silence trimming)."""
import json, os, subprocess, time, wave, requests

B = "http://127.0.0.1:3900"
REF = "voice/quentin_ref_8s.wav"
J = {"Content-Type": "application/json"}

def post(path, **kw):
    r = requests.post(B + path, timeout=kw.pop("timeout", 120), **kw)
    print(path, r.status_code, r.text[:200], flush=True)
    return r

# models: TTS + Whisper (transcribes the reference once, stored in the profile)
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

paras = [l.strip() for l in open("voice/animals.txt", encoding="utf-8") if l.strip()]
os.makedirs("out/parts", exist_ok=True)

def gen(text):
    data = {"text": text, "language": "English", "profile_id": pid,
            "effect_preset": "raw", "trim_engine_silence": "false"}
    with open(REF, "rb") as f:
        r = post("/generate", data=data, files={"ref_audio": f}, timeout=3000)
    if r.status_code == 403 and "model_licence_required" in r.text:  # owner-approved, non-commercial
        for m in r.json()["detail"]["models"]:
            post("/models/licenses/accept", headers=J, data=json.dumps(
                {"repo_id": m["repo_id"], "fingerprint": m["fingerprint"], "accepted": True}))
        with open(REF, "rb") as f:
            r = post("/generate", data=data, files={"ref_audio": f}, timeout=3000)
    r.raise_for_status()
    return r.content

parts = []
for i, t in enumerate(paras):
    for attempt in range(3):
        try:
            audio = gen(t); break
        except Exception as e:
            print("retry", i, e, flush=True)
            if attempt == 2: raise
    fn = f"out/parts/{i:03d}.wav"
    open(fn, "wb").write(audio)
    parts.append(fn)
    print(f"[{i+1}/{len(paras)}] done", flush=True)

# concat with a 0.7s gap between paragraphs, nothing trimmed
with wave.open(parts[0]) as w0:
    params = w0.getparams()
gap = b"\x00" * int(params.framerate * 0.7) * params.sampwidth * params.nchannels
with wave.open("out/animals_quentin.wav", "wb") as out:
    out.setparams(params)
    for i, fn in enumerate(parts):
        with wave.open(fn) as w:
            assert w.getframerate() == params.framerate and w.getnchannels() == params.nchannels
            out.writeframes(w.readframes(w.getnframes()))
        if i < len(parts) - 1:
            out.writeframes(gap)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/animals_quentin.wav",
                "-b:a", "192k", "out/animals_quentin.mp3"], check=True)
print("done", os.path.getsize("out/animals_quentin.mp3"))
