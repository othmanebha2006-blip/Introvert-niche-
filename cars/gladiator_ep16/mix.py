"""voice_clear + sfx (peak 0.12 x voice peak) -> master chain -> work/mix.wav (~ -10 LUFS)"""
import numpy as np, soundfile as sf, subprocess
v, sr = sf.read("work/voice_clear.wav", dtype="float32")
s, _ = sf.read("work/sfx.wav", dtype="float32")
if v.ndim > 1: v = v.mean(1)
n = max(len(v), len(s)); m = np.zeros(n, np.float32)
m[:len(v)] += v
m[:len(s)] += s / max(1e-6, np.abs(s).max()) * 0.12 * np.abs(v).max()
sf.write("work/premix.wav", m, sr)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "work/premix.wav", "-af",
                "acompressor=threshold=-20dB:ratio=3:attack=3:release=60:makeup=2,volume=9dB,"
                "alimiter=limit=0.85:attack=1:release=30:level=false,loudnorm=I=-10:TP=-1:LRA=7",
                "-ar", "48000", "-ac", "2", "work/mix.wav"], check=True)
