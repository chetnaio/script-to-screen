# script-to-screen
Script in, screens out. See SKILL.md (also saved as the Runable skill `script-to-screen`).
  python3 scripts/runable_reel.py examples/youtube-connect/spec.json ~/script-to-screen-out/yt [--render]   # Runable walkthrough reel
  python3 scripts/render.py scene.json out.mp4 [--still t1,t2] [--alpha]
  python3 scripts/build.py examples/millionaires/plan.json ~/script-to-screen-out [--audio vo.wav] [--stills]
  python3 scripts/html_to_png.py examples/millionaires/thumbnail.html examples/millionaires/thumbnail_final.png
  python3 scripts/render.py examples/motion-v3/scene.json out/app.mp4 --mb 6   # focus-card motion reel (references/motion-reel.md)
  python3 scripts/sfx_mix.py app.mp4 app.cues.json reel.mp4 [--keep-audio]       # sound effects from a cue sheet
  rig/   talking-head motion effects (references/talking-head-effects.md)
