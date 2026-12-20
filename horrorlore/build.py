"""ONE COMMAND: script -> finished vertical video.
python3 build.py episodes/<ep>                 # full final build
python3 build.py episodes/<ep> --preview       # fast look: preview stills sheet + hook sheet + motion sheet
python3 build.py episodes/<ep> --steps sound,compose,mux    # re-run only some steps
Steps (in order): voice  shots  anim  hook  sound  compose  mux  qa
  voice   : TTS (or your own takes in episodes/<ep>/voice/NNN.wav) + master timeline
  shots   : still shots, final quality (skips shots already rendered; --force to redo)
  anim    : animated shots, final quality
  hook    : monster-row hook (30 fps) + title card
  sound   : procedural music + SFX + voice chain + loudness (-15 LUFS like the refs)
  compose : captions, grade, flashes, push-ins -> work/<ep>/video.mp4
  mux     : video + mix -> work/<ep>/FINAL.mp4 (master) + FINAL_upload.mp4 (~15 Mbps)
  qa      : 30 fps QA sheets (hook frames, every shot, caption timing report)"""
import sys, os, subprocess, argparse, time, json, re
ROOT = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(); ap.add_argument('ep'); ap.add_argument('--preview', action='store_true')
ap.add_argument('--steps', default='voice,shots,anim,hook,sound,compose,mux,qa'); ap.add_argument('--force', action='store_true')
a = ap.parse_args()
ep = os.path.abspath(a.ep); name = os.path.basename(ep.rstrip('/')); wk = os.path.join(ROOT, 'work', name)
py = sys.executable


def run(*args):
    t = time.time(); print('>>', ' '.join(os.path.relpath(x, ROOT) if os.path.isabs(x) else x for x in args), flush=True)
    subprocess.run([py, *args], check=True, cwd=ROOT); print(f'   done in {time.time() - t:.0f}s', flush=True)


def anim_ids():
    src = open(os.path.join(ep, 'shots.py')).read(); out = []
    for m in re.finditer(r'\ndef (\w+)\(n\):(.*?)(?=\ndef |\Z)', src, re.S):
        if "mode='anim'" in m.group(2): out.append(m.group(1))
    tl = json.load(open(os.path.join(wk, 'timeline.json')))
    used = {s['id'] for s in tl['shots']}
    return [i for i in out if i in used]


def still_ids():
    tl = json.load(open(os.path.join(wk, 'timeline.json'))); an = set(anim_ids())
    return list(dict.fromkeys(s['id'] for s in tl['shots'] if s['id'] not in an))


T = os.path.join(ROOT, 'tools')
if a.preview:
    run(os.path.join(T, 'voice.py'), ep)
    run(os.path.join(T, 'render_shots.py'), ep, 'preview')
    run(os.path.join(T, 'render_hook.py'), ep, 'preview', 'both')
    run(os.path.join(T, 'motion_check.py'), ep)
    print('look at:', *(os.path.join('work', name, f) for f in ('preview_sheet.jpg', 'hook_preview/sheet.jpg', 'motion_sheet.jpg')))
    sys.exit()
steps = a.steps.split(',')
if 'voice' in steps: run(os.path.join(T, 'voice.py'), ep)
if 'shots' in steps:
    if a.force: os.environ['FORCE'] = '1'
    run(os.path.join(T, 'render_shots.py'), ep, 'final', *still_ids())
if 'anim' in steps: run(os.path.join(T, 'render_shots.py'), ep, 'final', *anim_ids())
if 'hook' in steps: run(os.path.join(T, 'render_hook.py'), ep, 'final', 'both')
if 'sound' in steps: run(os.path.join(T, 'sound.py'), ep)
if 'compose' in steps: run(os.path.join(T, 'compose.py'), ep)
if 'mux' in steps:
    out = os.path.join(wk, 'FINAL.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(wk, 'video.mp4'), '-i', os.path.join(wk, 'mix.wav'),
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-shortest', '-movflags', '+faststart', out], check=True)
    up = os.path.join(wk, 'FINAL_upload.mp4')          # ~15 Mbps H.264 High: TikTok/Shorts/Reels-friendly size
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out, '-c:v', 'libx264', '-preset', 'slow', '-crf', '19',
                    '-maxrate', '16M', '-bufsize', '32M', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-c:a', 'copy',
                    '-movflags', '+faststart', up], check=True)
    print('FINAL ->', out, '| upload copy ->', up)
if 'qa' in steps: run(os.path.join(T, 'qa.py'), ep)
