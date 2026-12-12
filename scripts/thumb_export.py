#!/usr/bin/env python3
"""thumb_export.py scene.json out_dir  - export every thumbnail variant of a scene's thumb shot as a 1280x720 PNG."""
import sys, json, base64, pathlib
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).resolve().parent.parent
scene_p = pathlib.Path(sys.argv[1]).resolve(); out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
scene = json.loads(scene_p.read_text())
def fix(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == 'src' and isinstance(v, str) and (scene_p.parent / v).exists(): o[k] = (scene_p.parent / v).resolve().as_uri()
            else: fix(v)
    elif isinstance(o, list): [fix(v) for v in o]
fix(scene)
shots = [s for s in scene['shots'] if s.get('kind') == 'thumb']
with sync_playwright() as p:
    b = p.chromium.launch(args=['--allow-file-access-from-files']); pg = b.new_page(viewport={'width': 1280, 'height': 720})
    for si, sh in enumerate(shots):
        for vi, v in enumerate(sh['thumb'].get('variants', [{}])):
            d = base64.b64encode(json.dumps({'th': sh['thumb'], 'v': v, 'scale': 1280 / 960}).encode()).decode()
            pg.goto((HERE / 'templates' / 'thumbnail.html').as_uri() + '?d=' + d); pg.wait_for_function("document.title==='ready'"); pg.wait_for_timeout(300)
            f = out / f"thumb-{si + 1}{'ABC'[vi]}.png"; pg.screenshot(path=str(f)); print(f)
    b.close()
