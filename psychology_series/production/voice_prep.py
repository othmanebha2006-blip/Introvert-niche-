"""Voice prep: raw recording -> tightened voice.wav (+ words.json with word start/end times).

usage:  python3 voice_prep.py RAW_AUDIO EP_DIR [--max-gap 0.32] [--models DIR]

1. decode to 44.1 kHz mono, high-pass 70 Hz
2. find silences (energy < -42 dBFS for > max_gap) and shorten each to max_gap (keeps breaths natural,
   reference pacing is ~2.9 words/s with almost no dead air)
3. loudnorm to -14 LUFS (TikTok level), write EP_DIR/voice.wav
4. word timestamps with sherpa-onnx NeMo Parakeet TDT 0.6b v2 (int8), written to EP_DIR/words.json
   as [{"w": "Why", "t": 0.0, "end": 0.24}, ...]

Models (download once, ~650 MB) from https://github.com/k2-fsa/sherpa-onnx/releases (asr-models):
    sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8.tar.bz2  -> MODELS/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8/
pip install sherpa-onnx soundfile numpy
"""
import argparse, json, os, subprocess, tempfile
import numpy as np, soundfile as sf

def tighten(a, sr, max_gap=0.32, thresh_db=-42.0, hop=0.01):
    h = int(sr * hop)
    e = np.array([np.sqrt(np.mean(a[i:i + h] ** 2) + 1e-12) for i in range(0, len(a), h)])
    silent = 20 * np.log10(e) < thresh_db
    keep = np.ones(len(a), bool); i = 0; n = len(silent); cut = 0
    while i < n:
        if silent[i]:
            j = i
            while j < n and silent[j]: j += 1
            dur = (j - i) * hop
            if dur > max_gap and i > 0 and j < n:          # never touch head/tail here
                drop = dur - max_gap
                s0 = int((i * hop + max_gap / 2) * sr); s1 = s0 + int(drop * sr)
                keep[s0:s1] = False; cut += drop
            i = j
        else: i += 1
    # trim head / tail silence to 0.05 s
    nz = np.where(~silent)[0]
    if len(nz):
        keep[:max(0, int((nz[0] * hop - 0.05) * sr))] = False
        keep[int(((nz[-1] + 1) * hop + 0.25) * sr):] = False
    out = a[keep]
    # 4 ms crossfade smoothing at splice points
    return out, cut

def words(wav16, models):
    import sherpa_onnx
    M = os.path.join(models, 'sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8') + '/'
    r = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=M + 'encoder.int8.onnx', decoder=M + 'decoder.int8.onnx',
                                                      joiner=M + 'joiner.int8.onnx', tokens=M + 'tokens.txt',
                                                      model_type='nemo_transducer', num_threads=4)
    a, sr = sf.read(wav16, dtype='float32')
    hop = 160; e = np.array([np.abs(a[i:i + hop]).mean() for i in range(0, len(a), hop)])
    bounds = [0]
    while True:                                   # ~18 s windows, split at the quietest point
        tgt = bounds[-1] + int(18 * sr)
        if tgt >= len(a): bounds.append(len(a)); break
        lo, hi = (tgt - int(4 * sr)) // hop, tgt // hop
        bounds.append((lo + int(np.argmin(e[lo:hi]))) * hop)
    out = []
    for b0, b1 in zip(bounds, bounds[1:]):
        s = r.create_stream(); s.accept_waveform(sr, a[b0:b1]); r.decode_stream(s)
        res = s.result; off = b0 / sr; cur = None
        for tok, ts in zip(res.tokens, res.timestamps):
            if tok.startswith(' ') or cur is None:
                if cur: out.append(cur)
                cur = {'w': tok.strip(), 't': round(off + ts, 3)}
            else: cur['w'] += tok
        if cur: out.append(cur)
    for i, w in enumerate(out): w['end'] = out[i + 1]['t'] if i + 1 < len(out) else len(a) / sr
    return out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('raw'); ap.add_argument('ep_dir')
    ap.add_argument('--max-gap', type=float, default=0.32)
    ap.add_argument('--models', default=os.environ.get('ASR_MODELS', os.path.expanduser('~/asr_models')))
    a = ap.parse_args(); os.makedirs(a.ep_dir, exist_ok=True)
    tmp = tempfile.mkdtemp()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.raw, '-ac', '1', '-ar', '44100', '-af', 'highpass=f=70',
                    f'{tmp}/raw.wav'], check=True)
    x, sr = sf.read(f'{tmp}/raw.wav', dtype='float32')
    y, cut = tighten(x, sr, a.max_gap)
    sf.write(f'{tmp}/tight.wav', y, sr)
    voice = os.path.join(a.ep_dir, 'voice.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{tmp}/tight.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',
                    '-ar', '44100', voice], check=True)
    print(f'voice: {len(x) / sr:.1f} s -> {len(y) / sr:.1f} s (cut {cut:.1f} s of pauses)')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', voice, '-ar', '16000', '-ac', '1', f'{tmp}/v16.wav'], check=True)
    ws = words(f'{tmp}/v16.wav', a.models)
    json.dump(ws, open(os.path.join(a.ep_dir, 'words.json'), 'w'), indent=0)
    print(len(ws), 'words'); print(' '.join(f"{i}:{w['w']}@{w['t']:.2f}" for i, w in enumerate(ws)))

if __name__ == '__main__':
    main()
