#!/usr/bin/env python3
"""Build a whole screenplay: render every beat's scene, join them, write cues and a storyboard.

  build.py plan.json outdir [--fps 30] [--audio voiceover.wav] [--only beat_id,...] [--stills]

plan.json:
{ "title": "...", "canvas": {"w":1920,"h":1080}, "bg": "#111",
  "beats": [ {"id":"b1", "script":"spoken line", "scene":"scenes/x.json", "mode":"recreated|real"} ] }

Writes outdir/clips/<id>.mp4, outdir/screenplay.mp4, outdir/cues.json (every sound moment on the
final timeline), outdir/storyboard.md (script line | scene | length | real-or-recreated) and warns when
a scene is much shorter or longer than its spoken line (about 2.6 words a second).
"""
import json, sys, subprocess, pathlib, argparse, re

HERE = pathlib.Path(__file__).resolve().parent
WPS = 2.6

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('plan'); ap.add_argument('out')
    ap.add_argument('--fps', type=int, default=30)
    ap.add_argument('--audio'); ap.add_argument('--only', default=''); ap.add_argument('--stills', action='store_true')
    a = ap.parse_args()
    plan_path = pathlib.Path(a.plan).resolve(); plan = json.loads(plan_path.read_text())
    out = pathlib.Path(a.out).resolve(); (out / 'clips').mkdir(parents=True, exist_ok=True)
    only = set(filter(None, a.only.split(',')))
    canvas = plan.get('canvas') or {'w': 1920, 'h': 1080}
    t0 = 0.0; clips = []; cues = []; rows = []; warns = []
    for b in plan['beats']:
        sp = (plan_path.parent / b['scene']).resolve()
        scene = json.loads(sp.read_text())
        scene['canvas'] = canvas
        if plan.get('bg') and 'bg' not in scene: scene['bg'] = plan['bg']
        tmp = sp.with_name(f'.{b["id"]}.build.json'); tmp.write_text(json.dumps(scene))
        clip = out / 'clips' / f'{b["id"]}.mp4'
        if not only or b['id'] in only or not clip.exists():
            cmd = [sys.executable, str(HERE / 'render.py'), str(tmp), str(clip), '--fps', str(a.fps)]
            subprocess.run(cmd, check=True)
        tmp.unlink(missing_ok=True)
        meta = json.loads(clip.with_suffix('.cues.json').read_text())
        dur = meta['duration']
        words = len(re.findall(r"[\w'$%.,-]+", b.get('script', ''))) if b.get('script') else 0
        est = words / WPS if words else None
        if est and (dur < est * 0.8 or dur > est * 1.35):
            warns.append(f'{b["id"]}: scene {dur:.1f}s vs about {est:.1f}s to say the line; trim the scene or retime its actions')
        for c in meta['cues']: cues.append({**c, 't': round(c['t'] + t0, 3), 'beat': b['id']})
        rows.append((b['id'], b.get('script', ''), scene['template'], dur, b.get('mode', 'recreated')))
        clips.append(clip); b['_t0'] = t0; t0 += dur
    lst = out / 'concat.txt'; lst.write_text(''.join(f"file '{c}'\n" for c in clips))
    final = out / 'screenplay.mp4'
    base = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', str(lst)]
    if a.audio:
        subprocess.run(base + ['-i', a.audio, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', str(final)], check=True)
    else:
        subprocess.run(base + ['-c', 'copy', str(final)], check=True)
    (out / 'cues.json').write_text(json.dumps({'total': round(t0, 3), 'cues': sorted(cues, key=lambda c: c['t'])}, indent=1))
    md = [f"# {plan.get('title', 'Screenplay')}", '', '| # | Spoken line | Screen | Length | Source |', '|---|---|---|---|---|']
    for i, (bid, sc, tp, d, m) in enumerate(rows, 1):
        md.append(f'| {i} | {sc} | {tp} | {d:.1f}s | {m} |')
    if warns: md += ['', '## Timing warnings'] + [f'- {w}' for w in warns]
    (out / 'storyboard.md').write_text('\n'.join(md) + '\n')
    if a.stills:
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(final), '-vf', 'fps=1/2,scale=480:-1,tile=4x5', '-frames:v', '1', str(out / 'contact.png')], check=True)
    print(f'{final} {t0:.1f}s, {len(cues)} cues'); [print('WARN', w) for w in warns]
main()
