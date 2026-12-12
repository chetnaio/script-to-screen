#!/usr/bin/env python3
"""html_to_png.py in.html out.png [W H]  - render an HTML file to a PNG (thumbnails, cards, props)."""
import sys, pathlib
from playwright.sync_api import sync_playwright
src, out = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2]
w, h = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (1280, 720)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': w, 'height': h})
    pg.goto(src.as_uri()); pg.wait_for_timeout(400); pg.screenshot(path=out); b.close()
