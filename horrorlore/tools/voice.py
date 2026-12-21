"""Narration + master timeline.
python3 tools/voice.py episodes/<ep>        -> work/<ep>/voice.wav + timeline.json
Each caption chunk is one TTS take (Kokoro am_onyx = deep male, ~88 Hz like the references),
trimmed, then placed on the timeline with the script's pauses. If episodes/<ep>/voice/<NN>.wav
exists (your own recorded takes, numbered in script order), it is used instead of TTS."""
import sys, os, re, json, importlib.util
import numpy as np, soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 24000
VOICE = os.environ.get('HL_VOICE', 'am_onyx')
HOOK_START = 0.07        # first caption frame in all refs
TITLE_FLASH = 4.57       # white flash
STORY_START_MIN = 7.55   # title card holds until here at least
END_FLASH_GAP = 0.45     # silence before final flash


def load_script(ep):
    spec = importlib.util.spec_from_file_location('script', os.path.join(ep, 'script.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def trim(a, thr=0.02, pad=0.02):
    env = np.convolve(np.abs(a), np.ones(240) / 240, 'same')
    idx = np.where(env > thr)[0]
    if len(idx) == 0: return a
    s = max(0, idx[0] - int(pad * SR)); e = min(len(a), idx[-1] + int(pad * SR))
    return a[s:e]


def tts_factory():
    from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(ROOT, 'assets/tts/kokoro-v1.0.onnx'), os.path.join(ROOT, 'assets/tts/voices-v1.0.bin'))
    def say(text, speed):
        a, sr = k.create(text, voice=VOICE, speed=speed, lang='en-us')
        assert sr == SR
        return trim(a.astype(np.float32))
    return say


def main(ep):
    S = load_script(ep); name = os.path.basename(ep.rstrip('/'))
    out = os.path.join(ROOT, 'work', name); os.makedirs(out, exist_ok=True)
    if getattr(S, 'VOICE_TRACK', False):
        return main_track(S, out)
    rec = os.path.join(ep, 'voice')
    say = None
    items = [('hook', c) for c in S.HOOK] + [('story', c) for c in S.STORY] + [('ending', c) for c in S.ENDING]
    takes = []
    for i, (part, (cap, spoken, red, shot, pause)) in enumerate(items):
        p = os.path.join(rec, f'{i:03d}.wav')
        if os.path.exists(p):
            a, sr = sf.read(p, dtype='float32')
            if a.ndim > 1: a = a.mean(1)
            if sr != SR:
                import subprocess
                a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
            a = trim(a)
        else:
            say = say or tts_factory()
            txt = spoken or cap
            txt = txt.replace('...', ',').replace('…', ',')
            txt = txt.strip(',').strip()
            if not txt.endswith(('.', '!', '?', ':')): txt += '.' if part != 'hook' else ''
            speed = {'hook': 1.32, 'story': 1.12, 'ending': 0.9}[part]
            a = say(txt.lower().capitalize(), speed)
        takes.append(dict(i=i, part=part, cap=cap, red=red, shot=shot, pause=pause, audio=a))
    # ---- layout
    t = HOOK_START; tl = []
    for tk in takes:
        if tk['part'] == 'story' and tl and tl[-1]['part'] == 'hook':
            t = max(t, STORY_START_MIN)
        if tk['part'] == 'ending' and tl[-1]['part'] == 'story':
            t += END_FLASH_GAP
            tk['flash'] = t; t += 0.07
        tk['t0'] = t; t += len(tk['audio']) / SR
        tk['t_speech_end'] = t
        gap = 0.03 + tk['pause']
        t += gap
        tl.append(tk)
    # hook must land before the flash: compress gaps if needed
    hook = [x for x in tl if x['part'] == 'hook']
    if hook[-1]['t_speech_end'] > TITLE_FLASH - 0.15:
        print('WARNING hook speech ends at', round(hook[-1]['t_speech_end'], 2), '- consider shortening')
    total = tl[-1]['t_speech_end'] + 1.4
    buf = np.zeros(int(total * SR) + SR, np.float32)
    for tk in tl:
        s = int(tk['t0'] * SR); buf[s:s + len(tk['audio'])] += tk['audio']
    sf.write(os.path.join(out, 'voice.wav'), buf, SR)
    # caption end = next caption start (captions stay until replaced), except before flash/title
    caps = []
    for j, tk in enumerate(tl):
        nxt = tl[j + 1]['t0'] if j + 1 < len(tl) else total
        if tk['part'] == 'hook' and (j + 1 == len(tl) or tl[j + 1]['part'] != 'hook'):
            # refs: the last hook caption clears when its word ends (3.83-4.03 s); landing + flash are caption-free
            nxt = min(TITLE_FLASH, tk['t_speech_end'] + 0.1)
        if tl[j + 1:j + 2] and tl[j + 1].get('flash'):
            nxt = tl[j + 1]['flash']
        caps.append(dict(i=tk['i'], part=tk['part'], text=tk['cap'], red=tk['red'], shot=tk['shot'],
                         t0=round(tk['t0'], 3), t1=round(nxt, 3), speech_end=round(tk['t_speech_end'], 3)))
    # shots = runs of equal shot ids
    shots = []
    for c in caps:
        if c['part'] == 'hook': continue
        if shots and shots[-1]['id'] == c['shot'] and shots[-1]['part'] == c['part']:
            shots[-1]['t1'] = c['t1']; shots[-1]['caps'].append(c['i'])
        else:
            shots.append(dict(id=c['shot'], part=c['part'], t0=c['t0'], t1=c['t1'], caps=[c['i']]))
    # first story shot starts right after the title card
    fl = [x for x in tl if x.get('flash')]
    tlj = dict(total=round(total, 3), title_flash=TITLE_FLASH, story_start=caps[len(hook)]['t0'],
               end_flash=round(fl[0]['flash'], 3) if fl else None, captions=caps, shots=shots, voice=VOICE)
    json.dump(tlj, open(os.path.join(out, 'timeline.json'), 'w'), indent=1)
    print('total', round(total, 2), 's | captions', len(caps), '| story shots', len(shots),
          '| hook ends', round(hook[-1]['t_speech_end'], 2), '| story starts', tlj['story_start'])


def _norm(w):
    return re.sub(r'[^a-z0-9]', '', w.lower())


def main_track(S, out):
    """Timeline from a finished soundtrack (tools/align.py): caption i = the next N Whisper words."""
    W = json.load(open(os.path.join(out, 'words.json')))['words']
    trk, sr = sf.read(os.path.join(out, 'track.wav'), dtype='float32')
    total = len(trk) / sr
    import subprocess
    v = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(out, 'track.wav'), '-ac', '1', '-ar', str(SR),
                                      '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
    sf.write(os.path.join(out, 'voice.wav'), v, SR)
    items = [('hook', c) for c in S.HOOK] + [('story', c) for c in S.STORY] + [('ending', c) for c in S.ENDING]
    p = 0; tl = []; bad = 0
    for i, (part, (cap, spoken, red, shot, pause)) in enumerate(items):
        toks = [t for t in re.split(r'\s+', (spoken or cap).replace('...', ' ').replace('"', ' ')) if _norm(t)]
        seg = W[p:p + len(toks)]
        if len(seg) < len(toks):
            raise SystemExit(f'script has more words than the track at caption {i} {cap!r}')
        got = ' '.join(x['w'] for x in seg)
        if [_norm(t) for t in toks] != [_norm(x['w']) for x in seg]:
            bad += 1; print(f'  check caption {i:3d} {cap!r:28s} <- track says {got!r}')
        p += len(toks)
        tl.append(dict(i=i, part=part, cap=cap, red=red, shot=shot, t0=seg[0]['t0'], t_speech_end=seg[-1]['t1']))
    if p != len(W): print(f'WARNING {len(W) - p} track words not covered by captions:', ' '.join(x['w'] for x in W[p:]))
    end_flash = getattr(S, 'END_FLASH', None)
    if end_flash is None:
        e = next(x for x in tl if x['part'] == 'ending'); end_flash = e['t0'] - 0.08
    caps = []
    for j, tk in enumerate(tl):
        nxt = tl[j + 1]['t0'] if j + 1 < len(tl) else total
        if tk['part'] == 'hook' and tl[j + 1]['part'] != 'hook':
            nxt = min(TITLE_FLASH, tk['t_speech_end'] + 0.1)
        if j + 1 < len(tl) and tk['part'] == 'story' and tl[j + 1]['part'] == 'ending':
            nxt = end_flash
        caps.append(dict(i=tk['i'], part=tk['part'], text=tk['cap'], red=tk['red'], shot=tk['shot'],
                         t0=round(tk['t0'], 3), t1=round(nxt, 3), speech_end=round(tk['t_speech_end'], 3)))
    story0 = next(c for c in caps if c['part'] == 'story')
    shots = []
    for c in caps:
        if c['part'] == 'hook': continue
        if shots and shots[-1]['id'] == c['shot'] and shots[-1]['part'] == c['part']:
            shots[-1]['t1'] = c['t1']; shots[-1]['caps'].append(c['i'])
        else:
            t0 = c['t0'] if shots else story0['t0']
            if shots and c['part'] == 'ending': t0 = end_flash
            if shots: shots[-1]['t1'] = t0
            shots.append(dict(id=c['shot'], part=c['part'], t0=t0, t1=c['t1'], caps=[c['i']]))
    shots[-1]['t1'] = round(total, 3)
    tlj = dict(total=round(total, 3), title_flash=TITLE_FLASH, story_start=story0['t0'], end_flash=round(end_flash, 3),
               captions=caps, shots=shots, voice='track')
    json.dump(tlj, open(os.path.join(out, 'timeline.json'), 'w'), indent=1)
    print('TRACK total', round(total, 2), 's | captions', len(caps), '| story shots', len(shots), '| mismatches', bad,
          '| story starts', story0['t0'], '| end flash', round(end_flash, 3))


if __name__ == '__main__':
    main(sys.argv[1])
