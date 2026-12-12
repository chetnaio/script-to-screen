# Made-thing beats: website, thumbnail, social post

Use when a script says Runable makes something to look at: a site or landing page, a YouTube thumbnail, an Instagram or LinkedIn post or carousel. Each beat is two shots in `motion_reel`: a `composer` shot with the prompt (attach a file chip with `composer.attach` when the ask is "for this video"), then the made thing being built on screen.

## Step 1: references from Pinterest first (Chetna, 9 Dec 2026)
Before designing any thumbnail, site or post, search Pinterest in the cloud browser (signed in as her) and pull 6 to 8 strong pins.
- Queries: `youtube thumbnail design bold text face`, `<niche> landing page web design`, `instagram carousel design <niche>`, plus one with her topic.
- Set the tab viewport to 1600x1400 so the grid shows; `tab.assets(["image"])` lists pin images. Swap `/236x/` for `/736x/` in the URL to download a sharp copy into `~/script-to-screen-out/refs/<kind>/`, and make a board image.
- Write down the patterns, not the designs: type (condensed Anton for thumbnails), word count, where the face sits, what overlaps what, colours, texture, props, labels. Recreate from the patterns with her content; never copy one pin's layout, art or words.
- Share the board with the result and say which pattern each version took.

## Step 2: landing page and carousel are AI-made (Chetna, 10 Dec 2026)
She rejected the HTML site and post beats. Make them with the seedance-kling-creatives workflow, from the Pinterest patterns:
1. Design stills with `openai/gpt-image-2.6-flare`, quality high, passing 2 to 3 pins as style references ("style only, do not copy text, logos, people or layout"). Landing page 1536x1024; carousel slides 1024x1280. Spell every word in quotes. Put real outputs inside (the actual thumbnails on the thumbnails slide). A transparent cut-out turns black: flatten it on the slide colour first.
2. 9:16 first frames (1088x1920) by editing the still into a device photo: laptop on a desk at golden hour; hand holding a phone with an Instagram post frame. For a swipe, make an end frame by editing the phone frame to show the next slide; fix small wrong text (slide counter) with one more edit.
3. `bytedance/seedance-2.5/image-to-video`, 720p, 5 s, `generate_audio: false` (about 2,310 credits each). Laptop: slow dolly push-in, steam, light; screen text unchanged. Phone: hold, then thumb swipe to the end frame. Small text softens at 720p; headlines stay sharp.
4. Into the reel: render the scene with the site and post shots removed (background and captions only), then `scripts/beat_swap.py` lays each clip as a rounded card (960x1400, top 70) over its window, slowed to fill it. Re-time the cues to what the clip shows, then `sfx_mix.py`.
Reference run: `~/script-to-screen-out/motion-v5/`, boards `site-board.jpg`, `post-board.jpg`.

## Shot kinds
- `site`: browser window, page fills block by block from shimmer skeletons, phone view slides in, cursor clicks Publish, address bar shows the URL with a lock and a Live pill. Keys: `site.brand nav eyebrow headline sub field button url color tint features[[title, body]]`, timing `phoneAt liveAt`.
- `thumb`: the thumbnail builds in layers on a 16:9 canvas (background, headline word slams, cut-out rises, lines draw, labels pop), then versions A, B, C, a Pick ring and the YouTube feed row. Built by `templates/assets/runable/thumbs.js`. Keys: `thumb.src pre word tag note title channel initial pick variants[{preset, src?, word?, tag?}]`, timing `variantsAt pickAt feedAt`.
  - `behind`: huge white word behind the head, deep red radial, grain, blurred props (invoices), boxed pre-line top-left, yellow tag bottom-left. From the BE DIFFERENT and FAILURE pins.
  - `strike`: paper and grid background, black word struck through in red behind a mono cut-out, white caption with a yellow underline. From the LUCK / IT'S HARD WORK pins.
  - `split`: mono cut-out left with a warm rim glow, stacked headline right in white and yellow, one small line and a drawn arrow. From the WHY and Control your MIND pins.
- `post`: slides fan out, fly into an Instagram post, carousel swipes with dots and counter, caption types with hashtags, heart fills. Keys: `post.handle initial caption slides[{title (wrap a word in *stars* to highlight), body}]`, timing `swipeAt[] likeAt`.

## Cut-outs
Use the RVM matted frames (`~/motion-rig/cut/NNNNN.png`, RGBA). Pick an expressive frame, crop from just above the hair to the chest, and keep any edge where the body runs out of frame on the canvas edge or the bottom. Say when the face is the AI avatar.

## Export
`python3 scripts/thumb_export.py scene.json out_dir` writes every thumbnail version as a 1280x720 PNG, ready to upload.
