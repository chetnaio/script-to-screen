# Motion reel (focus-card style): `motion_reel` template

The v3 "Connect YouTube" reel (approved by Chetna, 9 Dec 2026) is the reference: `examples/motion-v3/scene.json` in /home/user/script-to-screen, 24.8 s, 9:16, no face, proof first. One element on screen per shot, big word-popped captions, a cut on every phrase, brand tokens throughout. Use it for short "how to" reels where the app is shown as focus cards, not a whole screen (that is runable-reel.md).

## Run
```
python3 scripts/render.py examples/motion-v3/scene.json /tmp/x.png --still 1.3,5,8      # stills first
python3 scripts/render.py scene.json ~/script-to-screen-out/<name>/app.mp4 --mb 6        # about 20 min for 25 s
python3 scripts/sfx_mix.py app.mp4 app.cues.json <name>-reel.mp4 --gain 2               # sound effects from the cues
ffmpeg -i <name>-reel.mp4 -vf "fps=1/1.77,scale=270:480,tile=7x2" -frames:v 1 contact.png
```
`--mb 6 --shutter 0.6` averages 6 subframes on frames where the template reports motion (`window.__motion(t)` > 0: whips, zooms, pops); still frames render once. Same scene, same pixels. Leave `--mb` off for drafts (about 4 min).

## Scene fields
Top level: `template: "motion_reel"`, `canvas {w:1080,h:1920}`, `duration`, `timer {t0,t1,from,to}` (small top-centre stopwatch pill), `captions[] {t0,t1,text,keys[]}` (words pop in one by one, `keys` get the cyan highlight box).

`shots[]`, each `{kind, t0, t1, in, capTop?, captions?}`; `in` is the transition into the shot: `whip` (from the right, previous shot leaves left), `whipup`, `zoom`, `pop`, `cut`, `rise`. `capTop` moves the caption line; `captions:false` hides it.

| kind | Shows | Fields |
|---|---|---|
| `result` | hook headline over the finished result card (proof first) | `headline[]` (lines, `{yt}` = YouTube logo), `hlAt` (s into shot: highlight the best hook), `result {title,titleTag,hooksLabel,best,hooks[]}` |
| `connect` | Runable tile, link line, YouTube tile, green check, "Connected" pill | `checkAt` |
| `plugin` | Plugins page card: search typed, two result cards, cursor clicks + | `clickAt`, `plugin {name,search,desc,name2,desc2}` |
| `consent` | Google consent sheet (recreated), Select all, Continue | `selectAt`, `continueAt`, `consent {app,initial,avatarBg,email,scopes[]}`. Email is always a placeholder like name@channel.com and the avatar an initial |
| `composer` | Runable home composer: greeting, attached file chip, prompt lines typed, send | `top`, `sendAt`, `composer {greeting,model,attach{name,meta},lines[]}` |
| `stream` | prompt bubble, then the reply card streams in, best hook highlighted | `top`, `hlAt`, `scroll`, `result {...}` as in `result` |
| `cta` | Runable mark, "Comment WORD" in a cyan box, subline | `cta {word, sub}` |

Brand tokens (from runable.com): ink #1B140E, cream #FEFAF6, paper #FEFDFB, raised #F7F4F1, muted #6B5A50, hairline #EBE5E0, accent #00E7FF, accent text #00738F. Fonts IDGrotesk Bold/Semibold and Satoshi Medium in `templates/assets/runable/`.

## Cues and sound
`app.cues.json` types: hook_slam, chip_pop, click, typing_start, stream_start, success, cta, whoosh (on whips). `scripts/sfx_mix.py` maps them to the sounds in `templates/assets/sfx/`: pop, click, ticks, confirm. **No whoosh or swipe sound**: Chetna does not like it (9 Dec 2026), so whoosh/whip cues stay silent. `--keep-audio` keeps the clip's own voice under the effects; `--gain 2` gives about -6 dB peaks on a silent reel.

## What is recreated
The Google consent screen, the Connected state and the reply text are recreated, never captured. Say so on delivery, with the credit cost (0: local Chromium and ffmpeg).
