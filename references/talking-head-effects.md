# Talking-head motion effects (the rig)

Depth effects for talking-head footage, built to run on this computer with no Claude Code: titles orbiting the head, tiles bursting out from behind, the room going dark, glass tiles raining, freeze frame. Code: `/home/user/script-to-screen/rig/` (the full catalog of 21 plus transitions and caption looks: references/motion-effects-catalog.md in the project). Demo: the Viktor ad footage (`rig/clips/viktor-demo.js`), approved 9 Dec 2026. The Viktor footage is an AI avatar: say so whenever it is shown.

## How it works
1. `prep.py` cuts the clip to 1080x1920 frames (`cam/`), cuts the person out of every frame with RobustVideoMatting (`cut/`, RGBA), copies the audio and transcribes word timings with faster-whisper (`words.json`).
2. `rig.html` stacks four layers: room (the frame, or `plate.jpg`, an empty-room photo), behind (effects that go behind the person), me (the cut-out), front. `effects.js` holds the effects; `clip.js` places them on words.
3. `render.mjs` (puppeteer-core with Playwright's Chromium) seeks each frame, 4 subframes averaged for motion blur, and encodes with the clip's audio.

## Setup (once, on a fresh computer)
```
cd /home/user/script-to-screen/rig && bun install
mkdir -p models && curl -L -o models/rvm_resnet50_fp32.torchscript https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_resnet50_fp32.torchscript
pip install --user faster-whisper torch pillow numpy
```
torch.hub's RVM needs torchvision, which has no build for this torch, so use the TorchScript file. npm is broken here: use bun.

## Run (from rig/)
```
python3 prep.py input/clip.mov [input/empty-room.jpg] [--fps 24] [--seconds N]   # about 1.5 to 4.5 s a frame
cp clips/<name>.js clip.js
node render.mjs --still 0.5,6.4,10.6 --out out/s.png        # stills at every effect first
node render.mjs --check red --still ... --out out/red.png    # behind layer painted red: red must never cover the face
node render.mjs --out out/<name>-fx.mp4                       # about 3.5 min for 16 s
python3 ../scripts/sfx_mix.py out/<name>-fx.mp4 cues.json out/<name>-final.mp4 --keep-audio
```
`--meta other-words.json` uses a different timing file; `--start/--end` render part of it.

## clip.js
Each effect starts 0.08 s before its word (`word`, with `nth` for repeats; punctuation is ignored) and ends at `until` (seconds), usually the next cut. `RIG.head = {x,y}` is the top of the head in the 1080x1920 frame; measure it from `cut/` alpha per segment when the camera moves.

| Effect | Call | Notes |
|---|---|---|
| 01 Title orbit | `titleOrbit({title, word, until, size:68, rx:440, ry:70})` | letters ride a ring round `RIG.head`, behind on the far side. Keep the title to about 13 letters at size 68 or the ends squash |
| 03 Text behind | `textBehind({text, word, until, top, size, color})` | giant letters rise behind the person. Needs a still camera |
| 14 Tile scatter | `tileScatter({word, until, head:{x,y}, spots:[[x,y,tilt]]})` | app tiles burst out from behind the head to the spots; keep spots off the face |
| 18 Spotlight | `spotlight({word, until, lightTop})` | room dims and desaturates, a warm light sweeps in behind |
| 16 Glass rain | `glassRain({word, until, spots:[[x,y,size,near]]})` | `near:1` falls in front, others behind and soft |
| 17 Freeze frame | `freezeFrame({word, until, stamp, tagX, tagY})` | holds the frame 0.35 s after the word, greys it, pops a pause pill |

Tiles are drawn icons (chart, wave, play, ring, toggle, dots, cursor), not real app logos.

## Footage that works
A tripod clip with an empty-room photo of the same framing unlocks everything (text behind, wall effects). Handheld or AI footage with no plate works for orbit, scatter, spotlight, rain and freeze, which use the live frame as the room. Sound: pop on orbit and scatter, ticks on rain, click on freeze; no whoosh.
