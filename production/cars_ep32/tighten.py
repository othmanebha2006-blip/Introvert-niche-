"""Remove the pauses in the voiceover (rule, 29 Nov 2026): every silence >= 0.12 s becomes 0.04 s.
Writes the tightened voiceover.mp3 (original kept as voiceover_orig.mp3), remaps words.json and
saves build/timemap.json so the character (taken from the original recording) stays in sync."""
import json, os, subprocess, shutil, sys
import numpy as np

SR = 48000
KEEP = 0.04
MIN_PAUSE = 0.12
SHORT_PAUSE = 0.08     # shorter gaps are cut only when they sit between two words (never inside a word)
TH_DB = -40


def main(end_keep=None):
    if not os.path.exists('voiceover_orig.mp3'):
        shutil.copy('voiceover.mp3', 'voiceover_orig.mp3')
    if not os.path.exists('words_orig.json'):
        shutil.copy('words.json', 'words_orig.json')
    global WORDS_ORIG
    WORDS_ORIG = json.load(open('words_orig.json'))['words']
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', 'voiceover_orig.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                     capture_output=True).stdout, np.float32).astype(np.float64)
    hop = SR // 100
    n = len(a) // hop
    db = 20 * np.log10(np.sqrt((a[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
    q = db < TH_DB
    cuts, i = [], 0                                  # (start, end) of silence to remove, in seconds
    while i < n:
        if q[i]:
            j = i
            while j < n and q[j]:
                j += 1
            dur = (j - i) / 100
            between_words = any(abs(x['e'] - i / 100) < 0.06 or (x['e'] >= i / 100 - 0.03 and x['e'] <= j / 100 + 0.03) for x in WORDS_ORIG)
            if dur >= MIN_PAUSE or (dur >= SHORT_PAUSE and between_words):
                keep = KEEP
                if end_keep is not None and any(x['w'][-1] in '.?:!' and abs(x['e'] - i / 100) < 0.3 for x in WORDS_ORIG):
                    keep = end_keep            # a short breath at the end of a sentence
                s0 = i / 100 + keep / 2
                e0 = j / 100 - keep / 2
                if j >= n:                           # trailing silence: keep 0.3 s
                    e0 = len(a) / SR
                    s0 = i / 100 + 0.3
                if i == 0:
                    s0 = 0.0
                    e0 = j / 100 - 0.03
                if e0 > s0:
                    cuts.append((s0, e0))
            i = j
        else:
            i += 1
    # kept segments
    segs, prev = [], 0.0
    for s0, e0 in cuts:
        segs.append((prev, s0)); prev = e0
    segs.append((prev, len(a) / SR))
    segs = [(s, e) for s, e in segs if e - s > 0.005]
    out, tmap, tn = [], [], 0.0
    fade = int(0.008 * SR)
    for s, e in segs:
        piece = a[int(s * SR):int(e * SR)].copy()
        if len(piece) > 2 * fade:
            piece[:fade] *= np.linspace(0, 1, fade); piece[-fade:] *= np.linspace(1, 0, fade)
        tmap.append([s, e, tn]); tn += len(piece) / SR
        out.append(piece)
    y = np.concatenate(out)
    pcm = (np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '192k', 'voiceover.mp3'], input=pcm, check=True)

    def o2n(t):
        for s, e, ns in tmap:
            if t < s:
                return ns
            if t <= e:
                return ns + (t - s)
        return tmap[-1][2] + tmap[-1][1] - tmap[-1][0]
    w = json.load(open('words_orig.json'))
    for x in w['words']:
        x['s'], x['e'] = round(o2n(x['s']), 3), round(o2n(x['e']), 3)
    w['speech'] = [w['words'][0]['s'], w['words'][-1]['e']]
    json.dump(w, open('words.json', 'w'), indent=0)
    os.makedirs('build', exist_ok=True)
    json.dump({'segments': tmap}, open('build/timemap.json', 'w'))
    print(f'{len(cuts)} pauses cut, {len(a) / SR:.2f}s -> {tn:.2f}s (saved {len(a) / SR - tn:.2f}s)')


if __name__ == '__main__':
    main(float(sys.argv[1]) if len(sys.argv) > 1 else None)
