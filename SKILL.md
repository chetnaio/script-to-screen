---
name: script-to-screen
description: Turns a script or video idea into exact, realistic screen footage and motion graphics with no screen recording, such as a Runable walkthrough reel (connect a plugin like YouTube, attach a file, type the prompt, the reply streams in, Comment WORD CTA) with the whole Runable UI recreated, a Gmail inbox, an iMessage thread, a YouTube Studio upload or a stat card, rendered as deterministic mp4 clips with a cue sheet for sound effects. Use when Chetna gives a script and wants the screens, screen recordings or screenshots that go with it, says "turn this script into a reel", "recreate the Runable UI", "animate the whole workflow", "don't leave placeholders", "connect YouTube", "show the inbox", "mock this UI", "screenplay", "Comment YOUTUBE", or wants footage to drop into a scrapbook, creator or ad edit. Also focus-card motion reels, "21 Motion Graphics" effects on talking-head footage (orbit, scatter, spotlight, freeze), and website, thumbnail or social post build beats designed from Pinterest references.
---

# Script to screen

Project: /home/user/script-to-screen (code, templates, fonts, examples; the home folder carries over when the computer is rebuilt; GitHub: pengirlchetna/script-to-screen, private, main). Needs python3 playwright with Chromium and ffmpeg, both on this computer. If the folder is ever missing, say so to Chetna before rebuilding anything: the spec format and UI measurements are in this skill's references. Read the project's references before using or extending it:
- references/runable-reel.md (also in this skill): the Runable walkthrough reel, spec fields, anchors, what is real vs recreated
- references/templates.md: every template's scene fields
- references/new-template.md: cloning a new UI
- references/motion-reel.md (also in this skill): the focus-card motion reel, `motion_reel` template, motion blur, sound mix
- references/make-beats.md (also in this skill): Pinterest references first, then the site, thumbnail and post shots
- references/talking-head-effects.md (also in this skill): the effects rig for footage of a person
- references/motion-effects-catalog.md: every effect type by name, to pick from with her

## What it does
HTML/CSS clones of real UIs, driven by a pure render(t) timeline and captured frame by frame with Playwright and ffmpeg. Same scene JSON gives the same pixels every time. Cursor, camera zoom and highlight boxes aim at named anchors ("pl:yt:plus", "row:e7"), not pixels.

Templates: runable_app (home, plugins, Google sign-in and consent, chat with streaming reply), reel_overlay (9:16 hook title, step chips, TYPE THIS card, Comment WORD card), motion_reel (focus-card reel), gmail, imessage, youtube_studio, stat_card. Others (Instagram DM, WhatsApp, Slack, X, Stripe) are built with new-template.md.

## A. Runable walkthrough reel (her "connect YouTube" reel is the reference)
Use when the script shows doing something in Runable: connect a plugin, attach, prompt, result. Chetna wants the whole workflow animated, never blank "record this here" boxes.
1. **Beats.** One beat per spoken line. Give each a `do` action (proof, home, open_plugins, search_connect, oauth, connected_back, attach, type, send, output, cta), the step chip text, and for each prompt line the exact words typed. Open with `proof`: the finished result frozen on screen under the hook title, so the payoff shows in the first 3 seconds.
2. **Content.** Write the reply the way Runable would actually answer that prompt, with the claims it makes true (e.g. title character count shown and correct). Sidebar chat titles invented. Copy `examples/youtube-connect/spec.json` and edit it.
3. **Check the real UI first** when the flow touches a screen not in runable_app (a new plugin's card, another sign-in, a new reply layout): screenshot it in localBrowser, read computed styles (sizes, colors, fonts, copy), and build to that. Never connect or disconnect a plugin to get a screenshot without asking her.
4. **Draft:** `python3 scripts/runable_reel.py spec.json ~/script-to-screen-out/<name>` writes both scenes, beats.json and `contact.png` (middle frame of every beat). Read the contact sheet: cut-off text, the camera on the wrong spot, cursor off its target, overlay card covering the action. Fix and rerun (about 30 s).
5. **Time to her voice.** Without a VO the timing is estimated at 2.9 words a second. When she has a VO, transcribe it with word timings and set each beat's `t0`/`t1`; everything (typing speed, clicks, camera, callouts) re-times from those.
6. **Render:** add `--render` (about 3.5 min for 48 s, both tracks at once). Out: `<name>.mp4` (1080x1920, 30 fps), `<name>.cues.json` (hook_slam, whoosh, click, typing_start, drop, success, stream_start, chip_pop, cta, each tagged track app/overlay), `app.mp4` and `overlay.mov` (alpha) for an editor who wants the tracks apart.
7. **Deliver** with tools.artifacts.save: the mp4 and the cue sheet. Say in one line which screens are built from the real UI and which are recreated (consent screen, Connected state and reply text are always recreated) and that it cost 0 credits.

## B. Clips of other apps (inbox, texts, Studio, stats)
1. **Beats** into plan.json, each line as `script`. Texted -> imessage; emailed/replies/inbox -> gmail; upload/thumbnail/publish -> youtube_studio; a number or result -> stat_card. No template: build one first.
2. **Content** like real people write: varied lengths, lowercase typos, believable invented names and times, counts that agree across scenes.
3. **Time** at about 2.6 words a second, or word timings from the VO.
4. **Scene JSON** per beat, aimed at anchors. **Stills** first: `python3 scripts/render.py scene.json /tmp/x.png --still 2,5,8`.
5. **Build:** `python3 scripts/build.py plan.json ~/script-to-screen-out [--audio vo.wav] --stills` gives clips/, screenplay.mp4, cues.json, storyboard.md, contact.png.
6. **Deliver** screenplay.mp4, storyboard.md and cues.json; say which beats are recreated.

## C. Focus-card motion reel (her approved v3 "Connect YouTube" reel is the reference)
Use for a short how-to reel with no face where each step is one card: result first, connect, plugin, consent, composer, reply streaming, Comment WORD. Read references/motion-reel.md. Copy `examples/motion-v3/scene.json`, set shots and captions to the script's phrases, read stills, render with `--mb 6`, then `scripts/sfx_mix.py` for sound. Deliver the mp4, cue sheet and contact sheet.

## D. Motion effects on talking-head footage
Use when she gives a clip of a person (or an AI avatar) and wants the guide's effects on it. Read references/talking-head-effects.md: prep the clip, place effects on words in clip.js, check stills and the red check, render, mix sound with `--keep-audio`. Say when footage is an AI avatar.

## E. Made things: website, thumbnail, social post
Use when the script says Runable builds a site, a thumbnail or a post. First pull references from Pinterest and recreate from their patterns, then use the `site`, `thumb` and `post` shots in `motion_reel` after a composer shot. Read references/make-beats.md; `examples/motion-v4/scene.json` is the reference. Export thumbnails with `scripts/thumb_export.py`. Landing pages and carousels are AI-made, not HTML: design stills with gpt-image-2.6-flare from the Pinterest patterns, then a 9:16 device first frame and Seedance 2.5 image-to-video (laptop push-in, phone swipe with an end frame), placed as a card over the reel with `scripts/beat_swap.py` (see references/make-beats.md, Step 2).

## Rules
- Any thumbnail, website or social post design starts from 6 to 8 Pinterest references: copy patterns, never a pin's design (Chetna, 9 Dec 2026).
- Landing pages and carousels: Pinterest references, then made with the Seedance/Kling creatives workflow (AI stills and Seedance video), never only rebuilt in HTML (Chetna, 10 Dec 2026).
- Spell it **Runable** on screen even when her script says "runnable"; said "run-uh-bl".
- Privacy in every recreation: her email blurred and replaced by a placeholder, Google avatar replaced by an initial, invented chat history titles, no credit balance, no account alerts like "Reconnect your apps".
- No "Fictional demo" labels on drafts, but never present a staged result as real in captions or posts. Real results use real data and are marked real.
- No invented or overstated claims about Runable. Check a line against what the plugin does: the YouTube plugin drafts titles, hooks and descriptions; never say Runable runs the channel, posts or schedules. Flag such lines to her with a truer rewrite.
- Ad CTA, when used, is exactly "$5/month (billed yearly)", destination runable.com.
- Sound effects: pops, clicks, typing ticks, confirm. Never a whoosh or swipe sound (she dislikes it, 9 Dec 2026).
- HTML work is 0 credits (local Chromium and ffmpeg). Section E landing pages and carousels use media credits (two 5 s 720p Seedance 2.5 clips are about 4,620 plus the stills); say the cost. Generated media from the media skill over 5,000 credits needs her approval.

## Using it in edits
The reel mp4 stands alone; the cue sheet drives SFX in scrapbook-reel-edit, video-edit-core-principles and the style skills. Plan clips are 1920x1080 at 30 fps unless the plan sets a 9:16 canvas.

## Pitfalls
- Anything time-based comes from render(t): no CSS transitions, timers or randomness.
- Camera keys are sorted by time; a key meant for a later beat that lands earlier zooms the wrong screen. The contact sheet shows it.
- Image paths in scene JSON are relative to the scene file.
- A background render must cd into the project or use absolute paths.
- Props such as thumbnails: an HTML file and scripts/html_to_png.py, or the media skill.
