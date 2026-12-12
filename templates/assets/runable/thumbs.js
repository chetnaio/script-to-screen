// thumbs.js: YouTube thumbnail presets built from Pinterest reference patterns.
// THUMB(th, v) returns a 960x540 layered thumbnail. Every layer carries data-at (seconds after the
// shot starts) and data-fx (wipe | fade | slam | rise | draw | pop) so THUMB_ANIM can build it on screen.
// Presets: behind (big word behind the head), strike (word struck through, mono subject),
// split (mono subject left, stacked headline right). See references/make-beats.md.
(function () {
  const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const GSVG = "<svg xmlns='http://www.w3.org/2000/svg' width='240' height='240'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='3' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .55 0'/></filter><rect width='240' height='240' filter='url(#n)'/></svg>";
  const GRAIN = `url('data:image/svg+xml,${encodeURIComponent(GSVG).replace(/'/g, '%27')}')`;
  const grain = (o) => `<div style="position:absolute;inset:0;background-image:${GRAIN.replace(/"/g, '&quot;')};opacity:${o};mix-blend-mode:overlay"></div>`;
  const vignette = (o) => `<div style="position:absolute;inset:0;background:radial-gradient(ellipse 75% 75% at 50% 45%,transparent 45%,rgba(0,0,0,${o}) 100%)"></div>`;
  const L = (at, fx, style, inner = '', cls = '') => `<div class="tl ${cls}" data-at="${at}" data-fx="${fx}" style="position:absolute;${style}">${inner}</div>`;
  const invoice = (x, y, r, b, s) => L(.3, 'fade', `left:${x}px;top:${y}px;width:${150 * s}px;height:${190 * s}px;transform:rotate(${r}deg);filter:blur(${b}px);opacity:.55`,
    `<div style="width:100%;height:100%;background:#FBF6EE;border-radius:6px;padding:${14 * s}px;box-shadow:0 10px 30px rgba(0,0,0,.4)">
      <div style="font:700 ${16 * s}px IDG;color:#1B140E;letter-spacing:.06em">INVOICE</div>
      ${[70, 90, 55, 80].map((w) => `<div style="height:${6 * s}px;width:${w}%;background:#D9D0C6;border-radius:3px;margin-top:${11 * s}px"></div>`).join('')}
      <div style="margin-top:${16 * s}px;display:inline-block;border:${3 * s}px solid #D7262E;color:#D7262E;font:700 ${15 * s}px IDG;padding:${2 * s}px ${8 * s}px;transform:rotate(-8deg);border-radius:4px">OVERDUE</div></div>`);
  const subject = (src, style, filt) => L(.7, 'rise', style, `<img src="${src}" style="height:100%;display:block;filter:${filt}">`, 'tav');

  const P = {};
  P.behind = (th, v) => {
    const src = v.src || th.src;
    return `<div style="position:absolute;inset:0;background:radial-gradient(circle at 50% 42%,#E5262E 0%,#A3111A 42%,#2E0407 100%)"></div>
      ${L(.1, 'wipe', 'inset:0', grain(.35))}
      ${invoice(40, 150, -14, 2.5, 1)}${invoice(790, 40, 12, 3, .9)}${invoice(820, 300, -8, 1.5, 1.1)}${invoice(-30, 360, 10, 3.5, .9)}
      ${L(.45, 'slam', 'left:0;width:960px;top:62px;text-align:center;font:300px/1 Anton;color:#fff;letter-spacing:-2px;text-shadow:0 12px 40px rgba(0,0,0,.35)', esc(v.word || th.word))}
      ${subject(src, 'left:50%;bottom:0;height:505px;transform-origin:50% 100%;transform:translateX(-50%)', 'drop-shadow(0 0 28px rgba(0,0,0,.55)) saturate(1.1) contrast(1.08)')}
      ${vignette(.5)}
      ${L(1.25, 'pop', 'left:34px;top:22px;transform:rotate(-3deg)', `<span style="display:inline-block;background:#111;color:#fff;font:58px/1 Anton;text-transform:uppercase;padding:8px 16px 10px;border-radius:6px">${esc(v.pre || th.pre)}</span>`)}
      ${L(1.45, 'pop', 'left:30px;bottom:34px;transform:rotate(-4deg)', `<span style="display:inline-block;background:#FFD60A;color:#111;font:50px/1 Anton;text-transform:uppercase;padding:8px 16px 10px;border-radius:6px;box-shadow:0 10px 24px rgba(0,0,0,.35)">${esc(v.tag || th.tag)}</span>`)}`;
  };
  P.strike = (th, v) => {
    const src = v.src || th.src;
    return `<div style="position:absolute;inset:0;background:#ECE9E3"></div>
      ${L(.1, 'wipe', 'inset:0', `<div style="position:absolute;inset:0;background-image:linear-gradient(#0000000d 1px,transparent 1px),linear-gradient(90deg,#0000000d 1px,transparent 1px);background-size:48px 48px"></div>${grain(.5)}`)}
      ${L(.45, 'slam', 'left:0;width:960px;top:78px;text-align:center;font:300px/1 Anton;color:#141414;letter-spacing:-3px', esc(v.word || th.word))}
      ${L(1.0, 'draw', 'left:0;top:0;width:960px;height:540px', `<svg width="960" height="540"><path d="M40 238 L920 222" fill="none" stroke="#E5262A" stroke-width="30" stroke-linecap="round"/></svg>`)}
      ${subject(src, 'left:50%;bottom:0;height:470px;transform-origin:50% 100%;transform:translateX(-50%)', 'grayscale(1) contrast(1.25) brightness(1.05) drop-shadow(0 0 22px rgba(0,0,0,.3))')}
      ${L(1.3, 'pop', 'left:0;width:960px;bottom:44px;text-align:center', `<span style="font:700 62px/1 IDG;letter-spacing:-.03em;color:#fff;text-shadow:0 4px 0 #111,0 0 24px rgba(0,0,0,.6)">${esc(v.tag || th.tag)}</span>`)}
      ${L(1.55, 'draw', 'left:0;top:0;width:960px;height:540px', `<svg width="960" height="540"><path d="M300 512 Q480 524 660 508" fill="none" stroke="#FFD60A" stroke-width="10" stroke-linecap="round"/></svg>`)}
      ${L(1.15, 'pop', 'left:36px;top:20px', `<span style="font:50px/1 Anton;text-transform:uppercase;color:#E5262A">${esc(v.pre || th.pre)}</span>`)}`;
  };
  P.split = (th, v) => {
    const src = v.src || th.src;
    return `<div style="position:absolute;inset:0;background:radial-gradient(circle at 30% 50%,#8E1C14 0%,#5A0F0B 55%,#2A0605 100%)"></div>
      ${L(.1, 'wipe', 'inset:0', `${grain(.6)}<div style="position:absolute;left:-80px;top:20px;width:560px;height:560px;border-radius:50%;background:radial-gradient(circle,rgba(255,190,90,.35),transparent 65%)"></div>`)}
      ${subject(src, 'left:0;bottom:0;height:560px;transform-origin:30% 100%', 'grayscale(1) contrast(1.2) drop-shadow(0 0 2px rgba(255,220,150,.9)) drop-shadow(0 0 26px rgba(255,190,90,.45))')}
      ${vignette(.45)}
      ${L(.9, 'pop', 'left:506px;top:96px', `<span style="font:70px/1 Anton;text-transform:uppercase;color:#FEFAF6;letter-spacing:.5px">${esc(v.pre || th.pre)}</span>`)}
      ${L(.45, 'slam', 'left:500px;top:166px;font:156px/1 Anton;color:#F5C518;letter-spacing:-2px;text-shadow:0 10px 30px rgba(0,0,0,.35)', esc(v.word || th.word))}
      ${L(1.3, 'pop', 'left:508px;top:356px;width:400px', `<span style="font:600 26px/1.3 IDG;color:#FEFAF6;opacity:.85">${esc(v.note || th.note)}</span>`)}
      ${L(1.5, 'draw', 'left:0;top:0;width:960px;height:540px', `<svg width="960" height="540"><path d="M500 420 C 470 440, 452 410, 448 372" fill="none" stroke="#F5C518" stroke-width="9" stroke-linecap="round"/><path d="M430 392 L447 366 L468 388" fill="none" stroke="#F5C518" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/></svg>`)}`;
  };

  window.THUMB = (th, v = {}) => `<div class="tc" style="position:absolute;left:0;top:0;width:960px;height:540px;overflow:hidden;border-radius:${v.radius ?? 26}px">${(P[v.preset || th.preset || 'behind'])(th, v)}</div>`;

  const clamp = (x) => Math.max(0, Math.min(1, x));
  const expoOut = (x) => (x >= 1 ? 1 : 1 - Math.pow(2, -10 * x));
  const backOut = (x) => { const c = 1.9; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
  const cubic = (x) => (x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
  // u: seconds since the build started; speed > 1 builds faster
  window.THUMB_ANIM = (root, u, speed = 1) => {
    root.querySelectorAll('.tl').forEach((el) => {
      const at = +el.dataset.at / speed, fx = el.dataset.fx;
      const base = el.dataset.base ?? (el.dataset.base = el.style.transform || '');
      const k = clamp((u - at) / (fx === 'draw' ? .35 : .4));
      if (fx === 'wipe') { el.style.clipPath = `inset(0 ${100 - 100 * cubic(k)}% 0 0)`; return; }
      if (fx === 'fade') { el.style.opacity = '' ; el.style.visibility = k > 0 ? 'visible' : 'hidden'; el.firstElementChild && (el.firstElementChild.style.opacity = k); return; }
      if (fx === 'draw') { el.querySelectorAll('path').forEach((p, i) => { const Ln = p.getTotalLength(); const kk = clamp((u - at - i * .25) / (i ? .15 : .35)); p.style.strokeDasharray = Ln; p.style.strokeDashoffset = Ln * (1 - cubic(kk)); }); return; }
      el.style.opacity = clamp(k * 4);
      if (fx === 'slam') el.style.transform = `${base} scale(${1.6 - .6 * expoOut(k)})`;
      if (fx === 'rise') el.style.transform = `${base} translateY(${(1 - backOut(k)) * 340}px)`;
      if (fx === 'pop') el.style.transform = `${base} scale(${.4 + .6 * backOut(k)})`;
    });
  };
})();
