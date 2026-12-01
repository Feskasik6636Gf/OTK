import glob, subprocess, wave
files = sorted(glob.glob("dl/**/miller_part*.wav", recursive=True))
print(files)
with wave.open(files[0]) as w0:
    params = w0.getparams()
gap = b"\x00" * (int(params.framerate * 1.2) * params.sampwidth * params.nchannels)
with wave.open("out/miller_quentin.wav", "wb") as out:
    out.setparams(params)
    for i, fn in enumerate(files):
        with wave.open(fn) as w:
            out.writeframes(w.readframes(w.getnframes()))
        if i < len(files) - 1:
            out.writeframes(gap)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/miller_quentin.wav", "-b:a", "192k", "out/miller_quentin.mp3"], check=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/miller_quentin.wav", "out/miller_quentin.flac"], check=True)
