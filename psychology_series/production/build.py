"""One-command build for an episode.

usage:  python3 build.py ep01 /path/to/EP_DIR [--parts 4] [--fps 60] [--only-sheet]
EP_DIR must contain words.json + voice.wav (and mix.wav / mix_nomusic.wav from the audio script).
Outputs in EP_DIR: partN.mp4 -> video_noaudio.mp4 -> <ep>_mix.mp4 (+ _nomusic), qa_sheet.jpg, qa_30fps/ strips.
"""
import os, sys, subprocess, importlib, argparse, time
HERE = os.path.dirname(os.path.abspath(__file__))

def run(cmd, **kw):
    print('+', ' '.join(cmd) if isinstance(cmd, list) else cmd, flush=True); return subprocess.run(cmd, check=True, **kw)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('ep'); ap.add_argument('ep_dir')
    ap.add_argument('--parts', type=int, default=4); ap.add_argument('--fps', type=int, default=60)
    ap.add_argument('--only-sheet', action='store_true')
    a = ap.parse_args()
    env = dict(os.environ, EP_DIR=a.ep_dir, FPS=str(a.fps))
    script = os.path.join(HERE, a.ep + '.py')
    sys.path.insert(0, HERE); os.environ['EP_DIR'] = a.ep_dir
    mod = importlib.import_module(a.ep)
    import episode
    end = mod.END
    # QA contact sheet first (cheap) - every ~1.2 s
    times = [round(x * 1.2, 2) for x in range(int(end / 1.2) + 1)]
    episode.contact_sheet(mod.EP, times, os.path.join(a.ep_dir, 'qa_sheet.jpg'))
    if a.only_sheet: return
    t0 = time.time()
    procs = [subprocess.Popen(['python3', script, str(p), str(a.parts)], env=env,
                              stdout=open(os.path.join(a.ep_dir, f'log{p}.txt'), 'w'), stderr=subprocess.STDOUT) for p in range(a.parts)]
    for p in procs: p.wait()
    if any(p.returncode for p in procs): sys.exit('render failed, see log*.txt')
    print('rendered in', round(time.time() - t0), 's')
    with open(os.path.join(a.ep_dir, 'parts.txt'), 'w') as f:
        for p in range(a.parts): f.write(f"file '{a.ep_dir}/part{p}.mp4'\n")
    vid = os.path.join(a.ep_dir, 'video_noaudio.mp4')
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(a.ep_dir, 'parts.txt'), '-c', 'copy', vid])
    for mix, suffix in (('mix.wav', ''), ('mix_nomusic.wav', '_nomusic')):
        m = os.path.join(a.ep_dir, mix)
        if not os.path.exists(m): continue
        run(['ffmpeg', '-v', 'error', '-y', '-i', vid, '-i', m, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k',
             '-shortest', '-movflags', '+faststart', os.path.join(a.ep_dir, f'{a.ep}_mix{suffix}.mp4')])
    # 30 fps QA strips: 6 frames per row (0.2 s), one image per 4 s of video
    qd = os.path.join(a.ep_dir, 'qa_30fps'); os.makedirs(qd, exist_ok=True)
    run(['ffmpeg', '-v', 'error', '-y', '-i', vid, '-vf', 'fps=30,scale=180:320,tile=12x10', os.path.join(qd, 'strip_%03d.jpg')])

if __name__ == '__main__':
    main()
