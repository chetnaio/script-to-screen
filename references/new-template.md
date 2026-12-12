# Adding a template

1. Get ground truth first. Screenshot the real UI at 1920x1080 (cloudBrowser for public pages, localBrowser for signed-in ones, or ask for a screen grab). Measure the real spacing, fonts, colors, copy. Save it in references/<name>.png.
2. Copy templates/youtube_studio.html as a start. A template defines:
   - `window.DEVICE = {w,h,bg}`: its native pixel size.
   - `TEMPLATE.build(root, H)`: create DOM once. `H.S` is the scene JSON.
   - `TEMPLATE.render(t, H, root)`: set every style from time t only. No timers, no CSS transitions, no random. Any frame in any order must give the same pixels.
   - `TEMPLATE.anchor(name, t, H)`: return `{x,y,w,h}` in device pixels for cursor/camera/callout targets.
   - `TEMPLATE.cues(H)`: sound moments.
   - Helpers: `H.typed(text,t,at,cps)`, `H.easeOut`, `H.easeInOut`, `H.prog(t,start,dur)`, `H.keys`.
3. Render stills (`render.py scene.json /tmp/x.png --still t1,t2`), view them next to the reference, fix, repeat until a viewer would not notice.
4. Add the template and its scene fields to references/templates.md and an example scene.
