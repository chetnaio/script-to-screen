// Shared deterministic timeline core. A template defines:
//   window.DEVICE = {w,h,bg}            native size of the UI it draws
//   window.TEMPLATE.build(root)         creates DOM once
//   window.TEMPLATE.render(t, helpers)  sets state as a pure function of t (seconds)
// The renderer only ever calls window.__seek(t), so any frame can be rendered in any order.
(function () {
  const S = window.SCENE || {};
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const lerp = (a, b, k) => a + (b - a) * k;
  const easeInOut = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
  const easeOut = (x) => 1 - Math.pow(1 - x, 3);
  const prog = (t, start, dur) => clamp((t - start) / Math.max(dur, 1e-6));
  // keyframes [{t, ...props}] -> interpolated numeric props at t (eased between keys)
  function keys(arr, t, props, ease = easeInOut) {
    if (!arr || !arr.length) return null;
    if (t <= arr[0].t) return Object.fromEntries(props.map((p) => [p, arr[0][p]]));
    for (let i = 1; i < arr.length; i++) {
      if (t <= arr[i].t) {
        const a = arr[i - 1], b = arr[i], k = ease(prog(t, a.t, b.t - a.t));
        return Object.fromEntries(props.map((p) => [p, lerp(a[p] ?? b[p], b[p] ?? a[p], k)]));
      }
    }
    const l = arr[arr.length - 1];
    return Object.fromEntries(props.map((p) => [p, l[p]]));
  }
  function typed(text, t, start, cps = 18) {
    const n = Math.floor(Math.max(0, t - start) * cps);
    return text.slice(0, Math.min(text.length, n));
  }
  const H = { clamp, lerp, easeInOut, easeOut, prog, keys, typed, S };
  window.H = H;

  function boot() {
    const canvas = S.canvas || { w: 1920, h: 1080 };
    const dev = window.DEVICE || { w: 1920, h: 1080, bg: '#fff' };
    document.documentElement.style.cssText = 'margin:0;background:' + (S.bg || '#000');
    document.body.style.cssText = `margin:0;width:${canvas.w}px;height:${canvas.h}px;overflow:hidden;background:${S.bg || '#0b0b0f'};position:relative`;
    const cam = document.createElement('div');
    cam.id = 'cam';
    cam.style.cssText = `position:absolute;left:0;top:0;width:${dev.w}px;height:${dev.h}px;transform-origin:0 0;will-change:transform`;
    const root = document.createElement('div');
    root.id = 'device';
    root.style.cssText = `position:relative;width:${dev.w}px;height:${dev.h}px;overflow:hidden;background:${dev.bg};` + (dev.radius ? `border-radius:${dev.radius}px;` : '');
    cam.appendChild(root);
    document.body.appendChild(cam);
    // cursor + click ripple live on the device layer so they follow camera zoom
    const cur = document.createElement('div');
    cur.id = 'cursor';
    cur.style.cssText = 'position:absolute;left:0;top:0;width:36px;height:36px;z-index:9999;pointer-events:none;opacity:0;filter:drop-shadow(0 2px 3px rgba(0,0,0,.35))';
    cur.innerHTML = '<svg width="36" height="36" viewBox="0 0 24 24"><path d="M4 2l15 9.5-6.6 1.3 3.9 6.9-2.7 1.5-3.9-6.9L5 18.2z" fill="#111" stroke="#fff" stroke-width="1.4" stroke-linejoin="round"/></svg>';
    const rip = document.createElement('div');
    rip.id = 'ripple';
    rip.style.cssText = 'position:absolute;width:60px;height:60px;border-radius:50%;border:4px solid rgba(26,115,232,.8);z-index:9998;pointer-events:none;opacity:0';
    cam.appendChild(rip); cam.appendChild(cur);
    window.TEMPLATE.build(root, H);

    // symbolic targets: {t, target:"row:ab12", dx, dy} -> numeric x,y from the template's anchor(name,t)
    const resolve = (k) => {
      if (k.target && window.TEMPLATE.anchor) {
        const a = window.TEMPLATE.anchor(k.target, k.t, H);
        if (a) { k.x = a.x + (k.dx || 0); k.y = a.y + (k.dy || 0); }
      }
      return k;
    };
    (S.cursor || []).forEach(resolve);
    (S.camera || []).forEach(resolve);
    (S.cursor || []).forEach((k) => { if (k.o == null) k.o = 1; });

    // callouts: boxes/arrows drawn over the UI, {t0,t1,target|x,y,w,h,color,label,pad,style}
    const co = document.createElement('div');
    co.style.cssText = 'position:absolute;left:0;top:0;width:100%;height:100%;pointer-events:none;z-index:9000';
    root.appendChild(co);
    const callEls = (S.callouts || []).map((c) => {
      const el = document.createElement('div');
      el.style.cssText = 'position:absolute;box-sizing:border-box;opacity:0;border-radius:' + (c.radius ?? 10) + 'px';
      if (c.label) {
        const l = document.createElement('div');
        l.textContent = c.label;
        l.style.cssText = `position:absolute;left:0;top:-44px;background:${c.color || '#ff3b30'};color:#fff;font:700 24px Roboto,sans-serif;padding:6px 14px;border-radius:8px;white-space:nowrap`;
        el.appendChild(l);
      }
      co.appendChild(el); return el;
    });

    const fit = S.fit === 'height' ? canvas.h / dev.h : Math.min(canvas.w / dev.w, canvas.h / dev.h);
    window.__duration = S.duration || 5;
    // time-independent list of sound-effect moments for the editor: [{t,type,note}]
    window.__getCues = function () {
      const out = (window.TEMPLATE.cues ? window.TEMPLATE.cues(H) : []).slice();
      for (const k of S.cursor || []) if (k.click) out.push({ t: k.t, type: 'click' });
      return out.sort((a, b) => a.t - b.t);
    };
    window.__seek = function (t) {
      window.TEMPLATE.render(t, H, root);
      (S.callouts || []).forEach((c, i) => {
        const el = callEls[i];
        const k = (t >= c.t0 && t <= c.t1) ? Math.min(prog(t, c.t0, 0.25), 1 - prog(t, c.t1 - 0.2, 0.2)) : 0;
        el.style.opacity = easeOut(clamp(k));
        let r = c;
        if (c.target && window.TEMPLATE.anchor) { const a = window.TEMPLATE.anchor(c.target, t, H); if (a) r = { x: a.x, y: a.y, w: a.w, h: a.h }; }
        if (r.w == null) return;
        const pad = c.pad ?? 6, sc = 1.15 - 0.15 * easeOut(clamp(k));
        el.style.left = r.x - r.w / 2 - pad + 'px'; el.style.top = r.y - r.h / 2 - pad + 'px';
        el.style.width = r.w + pad * 2 + 'px'; el.style.height = r.h + pad * 2 + 'px';
        el.style.border = `${c.stroke ?? 5}px solid ${c.color || '#ff3b30'}`;
        el.style.boxShadow = c.glow === false ? '' : `0 0 0 9999px rgba(0,0,0,${c.dim ?? 0})`;
        el.style.transform = `scale(${sc})`;
      });
      // camera: keys {t,z,x,y} x,y = device point at canvas centre
      const c = keys(S.camera, t, ['z', 'x', 'y']) || { z: 1, x: dev.w / 2, y: dev.h / 2 };
      const sc = fit * c.z;
      cam.style.transform = `translate(${canvas.w / 2 - c.x * sc}px,${canvas.h / 2 - c.y * sc}px) scale(${sc})`;
      // cursor: keys {t,x,y,click}
      const cs = S.cursor;
      if (cs && cs.length && t >= cs[0].t - 0.2) {
        const p = keys(cs, t, ['x', 'y'], easeInOut);
        cur.style.opacity = clamp((t - (cs[0].t - 0.2)) / 0.2) * keys(cs, t, ['o'], (x) => x).o;
        cur.style.transform = `translate(${p.x - 6}px,${p.y - 3}px) scale(${1 - 0.12 * pulse(cs, t)})`;
        let rp = 0, rx = 0, ry = 0;
        for (const k of cs) if (k.click && t >= k.t && t < k.t + 0.5) { rp = (t - k.t) / 0.5; rx = k.x; ry = k.y; }
        rip.style.opacity = rp ? 1 - rp : 0;
        rip.style.transform = `translate(${rx - 30}px,${ry - 30}px) scale(${0.4 + rp})`;
      } else { cur.style.opacity = 0; rip.style.opacity = 0; }
    };
    window.__ready = true;
  }
  function pulse(cs, t) { let m = 0; for (const k of cs) if (k.click) m = Math.max(m, 1 - clamp(Math.abs(t - k.t) / 0.12)); return m; }
  window.addEventListener('DOMContentLoaded', () => {
    const go = () => boot();
    (document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve()).then(go);
  });
})();
