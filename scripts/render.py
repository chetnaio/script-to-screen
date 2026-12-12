#!/usr/bin/env python3
"""Render one scene JSON to MP4 (or stills) with headless Chromium.

  render.py scene.json out.mp4 [--fps 30] [--still 1.5,3.2] [--crf 16]

The scene's "template" names templates/<template>.html. Frames are rendered by calling
window.__seek(t) so the output is deterministic. Writes <out>.cues.json beside the video:
the moments (arrivals, clicks, sends) an editor should put a sound effect on.
"""
import json, subprocess, sys, os, argparse, pathlib
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent.parent

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('scene'); ap.add_argument('out')
    ap.add_argument('--fps', type=int, default=30)
    ap.add_argument('--crf', type=int, default=16)
    ap.add_argument('--still', default='')
    ap.add_argument('--mb', type=int, default=1, help='motion blur: subframes averaged on frames where the template reports motion (window.__motion)')
    ap.add_argument('--shutter', type=float, default=0.6, help='fraction of a frame the blur spans')
    ap.add_argument('--alpha', action='store_true', help='transparent background, ProRes 4444 .mov, for overlay tracks')
    a = ap.parse_args()
    scene_path = pathlib.Path(a.scene).resolve()
    scene = json.loads(scene_path.read_text())
    canvas = scene.get('canvas') or {'w': 1920, 'h': 1080}
    scene['canvas'] = canvas
    if a.alpha: scene['bg'] = 'transparent'; scene['alpha'] = True
    # relative asset paths (thumbnails, avatars) resolve against the scene file
    def absolutise(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ('src', 'image', 'thumb') and isinstance(v, str) and not v.startswith(('http', 'data:', 'file:')) and (scene_path.parent / v).exists():
                    o[k] = (scene_path.parent / v).resolve().as_uri()
                else: absolutise(v)
        elif isinstance(o, list):
            for v in o: absolutise(v)
    absolutise(scene)
    tpl = HERE / 'templates' / f"{scene['template']}.html"
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--allow-file-access-from-files', '--force-device-scale-factor=1', '--font-render-hinting=none'])
        pg = b.new_page(viewport={'width': canvas['w'], 'height': canvas['h']})
        pg.add_init_script('window.SCENE=' + json.dumps(scene))
        pg.on('console', lambda m: print('[page]', m.text) if m.type in ('error', 'warning') else None)
        pg.on('pageerror', lambda e: print('[pageerror]', e))
        pg.goto(tpl.as_uri())
        pg.wait_for_function('window.__ready===true', timeout=15000)
        pg.wait_for_timeout(400)  # images
        dur = pg.evaluate('window.__duration')
        cues = pg.evaluate('window.__getCues()')
        out = pathlib.Path(a.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        if a.still:
            for s in a.still.split(','):
                pg.evaluate(f'window.__seek({float(s)})')
                pg.wait_for_timeout(60)
                f = out.with_name(f'{out.stem}_{float(s):.2f}.png')
                pg.screenshot(path=str(f), omit_background=a.alpha); print(f)
        else:
            n = int(round(dur * a.fps))
            enc = ['-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le', '-vendor', 'apl0'] if a.alpha else ['-c:v', 'libx264', '-preset', 'medium', '-crf', str(a.crf), '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart']
            ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', str(a.fps), '-i', '-'] + enc + [str(out)], stdin=subprocess.PIPE)
            has_motion = a.mb > 1 and pg.evaluate('typeof window.__motion==="function"')
            if has_motion:
                import io, numpy as np
                from PIL import Image
            blurred = 0
            for i in range(n):
                t = i / a.fps
                if has_motion and pg.evaluate(f'window.__motion({t})') > 0:
                    acc = None
                    for j in range(a.mb):
                        pg.evaluate(f'window.__seek({t + (j / (a.mb - 1) - 0.5) * a.shutter / a.fps})')
                        im = np.asarray(Image.open(io.BytesIO(pg.screenshot(type='png', omit_background=a.alpha))), dtype=np.float32)
                        acc = im if acc is None else acc + im
                    buf = io.BytesIO(); Image.fromarray((acc / a.mb + 0.5).astype(np.uint8)).save(buf, 'PNG', compress_level=1)
                    ff.stdin.write(buf.getvalue()); blurred += 1
                else:
                    pg.evaluate(f'window.__seek({t})')
                    ff.stdin.write(pg.screenshot(type='png', omit_background=a.alpha))
            if has_motion: print(f'motion blur on {blurred} frames x{a.mb}')
            ff.stdin.close(); ff.wait()
            out.with_suffix('.cues.json').write_text(json.dumps({'duration': dur, 'fps': a.fps, 'cues': cues}, indent=1))
            print(f'{out} {dur}s {n} frames, {len(cues)} cues')
        b.close()
main()
