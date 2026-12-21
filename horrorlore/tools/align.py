"""Use YOUR OWN finished voiceover (or a full soundtrack: voice + music + SFX) instead of TTS.
python3 tools/align.py episodes/<ep> path/to/audio.(mp3|wav|m4a) [whisper_model]
  -> work/<ep>/track.wav  (44.1 kHz stereo copy of the audio; becomes the final mix as-is)
  -> work/<ep>/words.json (Whisper word timestamps)
  -> prints the transcript with times + a caption skeleton to paste into script.py
Then set VOICE_TRACK = True in script.py: tools/voice.py times every caption from words.json
(one caption = the next N words, N = word count of `spoken` or the caption text), and
tools/sound.py uses track.wav as the mix (no procedural music: the track already has it).
Needs `pip install openai-whisper` (+ the model download from openaipublic.azureedge.net)."""
import sys, os, json, subprocess, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(ep, src, model='medium.en'):
    name = os.path.basename(ep.rstrip('/')); wk = os.path.join(ROOT, 'work', name); os.makedirs(wk, exist_ok=True)
    trk = os.path.join(wk, 'track.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-ac', '2', '-ar', '44100', trk], check=True)
    import whisper
    r = whisper.load_model(model).transcribe(trk, word_timestamps=True, language='en', fp16=False)
    words = [dict(w=w['word'].strip(), t0=round(w['start'], 3), t1=round(w['end'], 3)) for s in r['segments'] for w in s['words']]
    json.dump(dict(text=r['text'], words=words), open(os.path.join(wk, 'words.json'), 'w'), indent=0)
    for s in r['segments']:
        print(f"{s['start']:6.2f}  {s['text'].strip()}")
    print('\n# caption skeleton (split on punctuation; trim to 1-4 words per caption by hand):')
    cur = []
    for w in words:
        cur.append(w)
        if re.search(r'[.,?!:;]$', w['w']) or len(cur) == 4:
            txt = ' '.join(x['w'] for x in cur)
            print(f"    ({txt.upper()!r}, None, False, 'shot', 0.0),   # {cur[0]['t0']:.2f}")
            cur = []
    print('wrote', trk, 'and words.json')


if __name__ == '__main__':
    main(*sys.argv[1:])
