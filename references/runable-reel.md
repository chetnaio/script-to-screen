# Runable walkthrough reel: spec, templates, anchors

One spec JSON turns a "connect X to Runable, then ask it Y" script into a finished 9:16 reel with the whole Runable UI recreated as motion graphics. `scripts/runable_reel.py spec.json OUTDIR [--render]` writes:

| File | What |
|---|---|
| `beats.json` | beat ids, actions, t0/t1, spoken line |
| `scene_app.json` | app track: `runable_app` template on a 1080x1920 canvas, device 1440x900 scaled by the camera |
| `scene_overlay.json` | overlay track: `reel_overlay` (hook title, step chips, TYPE THIS prompt card, CTA card, VO subtitles in non-alpha preview only) |
| `stills/`, `contact.png` | middle frame of every beat, app + overlay composited, 7 across. Read it before rendering |
| `app.mp4`, `app.cues.json` | with `--render` |
| `overlay.mov`, `overlay.cues.json` | ProRes 4444 alpha, about 200 MB for 48 s. Keep it for editors who restyle captions |
| `<name>.mp4`, `<name>.cues.json` | composite (libx264 crf 18) and merged cue sheet, each cue tagged `track: app|overlay` |

Both tracks render in parallel, about 3.5 min for 48 s at 30 fps on this computer. 0 credits: it is all local Chromium + ffmpeg.

## Spec fields
- `name`: output file stem.
- `wps` (2.9) and `out_len` (4.0 s for the silent output beat): timing estimate when there is no voiceover yet. Once there is a VO, put real word timings in each beat's `t0`/`t1` (seconds); those win over the estimate. Last beat's `t1` is then the total.
- `beats[]`: `{id, do, line, chip?, n?, hook?, prompt?, t0?, t1?}`. `line` is the spoken line as written (null for a silent beat). `chip` is the step pill text, `n` its red number. `hook` is the big title over the first beat. `prompt` is one line of what gets typed; consecutive `type` beats build the TYPE THIS card and the composer text together.
- `do` drives the app track. Each action is used once, in this order; leave out what the script does not have:

| do | What the app track shows |
|---|---|
| `proof` | hook: the finished chat reply frozen at its end state (proof first), slow push-in |
| `home` | Runable home, greeting, composer, idle |
| `open_plugins` | cursor to sidebar Plugins, click, plugins page |
| `search_connect` | types `plugin.search` in the search box, results swap in, hover target card, click its + |
| `oauth` | Google chooser, pick account, consent screen, Select all, Continue, popup closes (Google-auth plugins only; omit for others and the card flips to Connected after the click) |
| `connected_back` | Connected pill + toast, cursor to New task |
| `attach` | a file drags in from off-screen onto the composer, uploads (ring), chip shows |
| `type` | the prompt types into the composer in sync with the overlay card |
| `send` | send button boxed, click, chat screen, Thinking |
| `output` | reply streams (title, numbered list, paragraphs), `highlight` ids get boxed yellow then red |
| `cta` | last chat frame held under the Comment WORD card |

- `plugin`: `{name, search, target, results?, oauthApp, scopes?, scopeIcon, toast}`. `results` are the cards after searching: `[{t, d, icon, id?}]`, `icon` a key of `assets/runable/icons.js` (youtube, instagram, facebook, x, google, microsoft, ...) or an image path; the card with `id == target` is the one clicked. Default is YouTube + YouTube Analytics. `scopes` are the consent lines as Google words them.
- `account`: `{name, initial, bg, email}` on the Google chooser. The email always renders blurred; still pass a placeholder (`name@channel.com`), never the real one.
- `attach`: `{name, meta}` file chip, e.g. `{"name": "connect-youtube-final.mp4", "meta": "Video · 48 MB"}`.
- `chat`: `{title, reply[]}`. Reply blocks: `{type: "h"|"p"|"li", text, id?, n?, tag?}`. `**bold**` works. `tag` is a small pill after the block (e.g. a character count `53/60`). Give an `id` to anything you will box.
- `highlight`: reply block ids to box during the output beat.
- `cta`: `{word, sub, hold}`: "Comment WORD" card for the last `hold` seconds.
- `user` `{name, initial, avatarBg}`, `greeting`, `history[{title, dot?}]` (sidebar chat titles: always made up), `placeholder`, `model`.

## Templates
`templates/runable_app.html` (device 1440x900, real measurements): sidebar 260 px rgb(244,241,238), body rgb(254,253,251), text rgb(6,6,6), muted rgb(107,90,80), IDGrotesk fonts, composer 640 wide at x530 y329, plugin cards 335x83 at x332/683/1033, Google popup 497x832. Screens: `home`, `plugins`, `chat`, plus the Google popup and toast. `screens[{t, s, freeze?, placeholder?}]`: `freeze` pins a screen's clock (the proof hook shows the chat at its final state).
Anchors for cursor/camera/callouts: `nav:newtask|artifacts|scheduled|plugins|notetaker|explore`, `home:composer|text|plus|send`, `pl:search`, `pl:<id>:card|plus` (discover grid YouTube is `yt0`, search result is the plugin `target`), `g:account|selectall|continue`, `chat:user`, `out:reply`, `out:<block id>`.
Camera: `{t, x, y, z}` where x,y is the device point at the canvas centre and z is over the fit scale (1080/1440 = 0.75). The chat column is 720 wide, so z up to 1.9 keeps both margins; 2.0 to 2.45 for buttons and the consent screen. Keys are sorted by time, so check that no later-beat key lands inside an earlier beat.

`templates/reel_overlay.html` (1080x1920): `hooks[{t0,t1,text}]`, `chips[{t0,t1,n,text}]`, `prompt{t0,t1,lines[{at,text,cps}]}`, `cta{t0,t1,word,sub,avatar}`, `vo[{t0,t1,text}]` and `slots[]` (dashed "REAL RECORDING" boxes; only for an animatic, the reel uses none). With `--alpha`, `bg` goes transparent and VO subtitles and slots are dropped.

## What is real and what is recreated
Built from screenshots + computed styles of the live app: home, sidebar, plugins page and search, Google account chooser, chat screen. Recreated without a capture: the consent screen (capturing it would create a second connection), the Connected state and toast, the reply text (written for the video, not a real run). Say which is which when delivering.

## Privacy, always
Real email blurred and replaced by a placeholder, Google avatar replaced by an initial, sidebar chat titles made up, no credit balance, no "Reconnect your apps" or other account alerts. Never connect or disconnect a plugin to get a screenshot without asking.
