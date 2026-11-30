"""Append the 'and if you want to learn more about cars, follow me.' line (same voice) from episode 6.
Builds a new voiceover_orig.mp3 / words_orig.json (combined original timeline) + build/append.json for the character."""
import json, os, shutil, subprocess
import numpy as np

SR = 48000
SRC_EP = '../cars_ep6'
SEG = (57.95, 60.45)          # CTA span in episode 6's recording (silence before 'and' -> after 'me.')


def load(f):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True).stdout, np.float32).astype(np.float64)


for a, b in (('voiceover_orig.mp3', 'voiceover_orig_main.mp3'), ('words_orig.json', 'words_orig_main.json')):
    if not os.path.exists(b):
        shutil.copy(a, b)
main = load('voiceover_orig_main.mp3')
wm = json.load(open('words_orig_main.json'))
cut = wm['words'][-1]['e'] + 0.05
cta = load(os.path.join(SRC_EP, 'voiceover.mp3'))[int(SEG[0] * SR):int(SEG[1] * SR)]
r_main = np.sqrt(np.mean(main[np.abs(main) > 0.02] ** 2)); r_cta = np.sqrt(np.mean(cta[np.abs(cta) > 0.02] ** 2))
cta = cta * (r_main / r_cta)                                   # same loudness as the rest
app = cut + 0.5
y = np.concatenate([main[:int(cut * SR)], np.zeros(int(0.5 * SR)), cta])
pcm = (np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '192k', 'voiceover_orig.mp3'], input=pcm, check=True)
w6 = json.load(open(os.path.join(SRC_EP, 'words.json')))['words']
i = [k for k, x in enumerate(w6) if x['w'] == 'and' and w6[k + 1]['w'] == 'if'][-1]
add = []
for x in w6[i:]:
    s = max(x['s'], 58.08) if x['w'] == 'and' else x['s']      # 'and' onset snapped to the real sound (58.08)
    add.append(dict(w=x['w'], s=round(s - SEG[0] + app, 3), e=round(x['e'] - SEG[0] + app, 3)))
wm['words'] = wm['words'] + add
json.dump(wm, open('words_orig.json', 'w'), indent=0)
json.dump({'app_at': app, 'src_start': SEG[0], 'char_dir': os.path.join(SRC_EP, 'build', 'char')}, open('build/append.json', 'w'))
print('ratio', round(r_main / r_cta, 3), 'appended at', round(app, 2), 'total', round(len(y) / SR, 2), 'words', len(wm['words']))
