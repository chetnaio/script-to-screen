// One block per effect prompt. Each: addEffect({ name, at, build(L,h), seek(t,L,h) }).
// RIG.head = top-of-head point in the 1080x1920 frame (set from your clip).
window.RIG = Object.assign({ head: { x: 553, y: 600 } }, window.RIG || {});
(function(){ const s=document.createElement("style");
  s.textContent='@font-face{font-family:Heavy;src:url(assets/IDGroteskBold.woff2) format("woff2");font-weight:800}';
  document.head.appendChild(s); })();

// ---------- 01. TITLE ORBIT ----------
window.titleOrbit = function({ title = "TITLE ORBIT", word = null, at = 0.5, until = 1e9, size = 88, rx = 362, ry = 62 } = {}){
  const fx = { name: "Title orbit", letters: [] };
  fx.build = (L) => {
    fx.t0 = (word && wordAt(word)) ?? at;
    const { x: hx, y: hy } = RIG.head;
    fx.c = { hx, hy, rx, ry };
    const ring = document.createElement("div");
    Object.assign(ring.style, { position:"absolute", left:(hx-rx-10)+"px", top:(hy-ry-10)+"px", width:(2*rx+20)+"px", height:(2*ry+20)+"px",
      borderRadius:"50%", border:"3px solid rgba(120,180,255,.95)", boxShadow:"0 0 18px 4px rgba(80,150,255,.65), inset 0 0 14px rgba(80,150,255,.5)", opacity:0 });
    L.behind.appendChild(ring); fx.ring = ring;
    const cv = document.createElement("canvas").getContext("2d"); cv.font = `800 ${size}px Heavy`;
    const chars = [...title]; const widths = chars.map(ch => cv.measureText(ch).width + (ch === " " ? 6 : 4));
    const circ = Math.PI * (3*(rx+ry) - Math.sqrt((3*rx+ry)*(rx+3*ry)));   // ellipse perimeter
    const total = widths.reduce((a,b)=>a+b,0); let acc = 0;
    chars.forEach((ch,i) => {
      const mid = acc + widths[i]/2; acc += widths[i];
      const theta = ((mid - total/2) / circ) * 2*Math.PI;
      const mk = (layer, back) => { const d = document.createElement("div"); d.textContent = ch;
        Object.assign(d.style, { position:"absolute", left:0, top:0, font:`800 ${size}px/1 Heavy`, color:"#fff", whiteSpace:"pre",
          textShadow:"0 0 18px rgba(90,160,255,.9), 0 0 4px rgba(90,160,255,.8)", willChange:"transform",
          filter: back ? "blur(1.6px)" : "none" }); layer.appendChild(d); return d; };
      fx.letters.push({ theta, w: widths[i], front: mk(L.front,false), back: mk(L.behind,true) });
    });
  };
  fx.seek = (t, L, { prog, E }) => {
    const { hx, hy, rx, ry } = fx.c;
    const p = prog(t, fx.t0, 1.0, E.expoOut);
    const rot = -2*Math.PI*(1-p);                       // one full loop, settles at the front
    const vis = t >= fx.t0 - 0.0001 && t < until;
    fx.ring.style.opacity = vis ? prog(t, fx.t0 + 0.1, 0.4, E.inOut) : 0;
    for (const l of fx.letters) {
      const a = l.theta + rot, depth = Math.cos(a);
      const x = hx + rx*Math.sin(a), y = hy + ry*depth;
      const sx = Math.max(0.12, Math.abs(depth));
      const tf = `translate(${x - l.w/2}px, ${y - size*0.75}px) scaleX(${sx.toFixed(3)})`;
      l.front.style.transform = l.back.style.transform = tf;
      l.front.style.opacity = vis && depth >= 0 ? 1 : 0;
      l.back.style.opacity = vis && depth < 0 ? 0.55 : 0;
    }
  };
  addEffect(fx); return fx;
};

const inWin = (t, a, b) => t >= a - 1e-4 && t < b;
const startOf = (o) => (o.word && wordAt(o.word, o.nth || 1)) ?? o.at;
function abs(el, css){ el.style.position = "absolute"; Object.assign(el.style, css); return el; }

// ---------- 03. TEXT BEHIND ----------
window.textBehind = function(o){
  const fx = { name: "Text behind", chars: [] };
  fx.build = (L) => { fx.t0 = startOf(o);
    const wrap = abs(document.createElement("div"), { left: 0, top: (o.top ?? 120) + "px", width: "1080px", display: "flex", justifyContent: "center" });
    [...o.text].forEach(ch => { const d = document.createElement("div"); d.textContent = ch;
      Object.assign(d.style, { font: `800 ${o.size || 700}px/0.8 Heavy`, color: o.color || "#1D1D1F", letterSpacing: "-0.04em" });
      wrap.appendChild(d); fx.chars.push(d); });
    L.behind.appendChild(wrap); fx.wrap = wrap; };
  fx.seek = (t, L, { prog, E }) => { const on = inWin(t, fx.t0, o.until); fx.wrap.style.opacity = on ? 1 : 0;
    fx.chars.forEach((d, i) => { const p = prog(t, fx.t0 + i * 0.08, 0.7, E.expoOut);
      d.style.transform = `translateY(${(1 - p) * 560}px)`; d.style.filter = `blur(${(1 - p) * 10}px)`; }); };
  addEffect(fx); return fx;
};

// ---------- 14. TILE SCATTER ----------
window.tileScatter = function(o){
  const fx = { name: "Tile scatter", tiles: [] };
  fx.build = (L, h) => { fx.t0 = startOf(o); const S = 230;
    o.spots.forEach((sp, i) => { const el = h.tile(h.KINDS[i % h.KINDS.length], S); L.behind.appendChild(el);
      fx.tiles.push({ el, sp, spin: (i % 2 ? -25 : 25), tilt: sp[2] ?? ((i * 37) % 25 - 12) }); });
    fx.S = S; };
  fx.seek = (t, L, { prog, E, lerp }) => { const on = inWin(t, fx.t0 - 0.4, o.until); const { x: hx, y: hy } = o.head;
    fx.tiles.forEach((k, i) => { const p = prog(t, fx.t0 + i * 0.02, 0.6, E.expoOut);
      const x = lerp(hx, k.sp[0], p) - fx.S / 2, y = lerp(hy, k.sp[1], p) - fx.S / 2;
      const sc = lerp(0.7, 1, p), rot = lerp(k.spin, k.tilt, p);
      k.el.style.transform = `translate(${x}px,${y}px) rotate(${rot}deg) scale(${sc})`;
      k.el.style.filter = `blur(${(1 - p) * 6}px)`; k.el.style.opacity = on ? 1 : 0; }); };
  addEffect(fx); return fx;
};

// ---------- 18. SPOTLIGHT ----------
window.spotlight = function(o){
  const fx = { name: "Spotlight" };
  fx.build = (L) => { fx.t0 = startOf(o);
    fx.light = abs(document.createElement("div"), { left: 0, top: (o.lightTop ?? 200) + "px", width: "1080px", height: "1200px", borderRadius: "50%",
      background: "radial-gradient(closest-side, rgba(255,214,160,.55), rgba(255,190,120,.22) 55%, transparent 100%)", mixBlendMode: "screen", opacity: 0 });
    L.behind.appendChild(fx.light); };
  fx.seek = (t, L, { prog, E }) => { const on = inWin(t, fx.t0, o.until); const p = on ? prog(t, fx.t0, 0.6, E.inOut) : 0;
    if (on) L.room.style.filter = `brightness(${1 - 0.8 * p}) saturate(${1 - 0.4 * p})`;
    fx.light.style.opacity = p; fx.light.style.transform = `translateX(${(1 - p) * -545}px)`; };
  addEffect(fx); return fx;
};

// ---------- 16. GLASS RAIN ----------
window.glassRain = function(o){
  const fx = { name: "Glass rain", tiles: [] };
  fx.build = (L, h) => { fx.t0 = startOf(o);
    o.spots.forEach(([x, y, s, near], i) => {
      const box = abs(document.createElement("div"), { left: (x - s / 2) + "px", top: (y - s / 2) + "px", width: s + "px", height: s + "px" });
      const streak = abs(document.createElement("div"), { left: (s * 0.35) + "px", bottom: s + "px", width: (s * 0.3) + "px", height: "260px",
        background: "linear-gradient(to top, rgba(255,255,255,.75), rgba(255,255,255,0))", borderRadius: "40px", filter: "blur(6px)" });
      const el = h.tile(h.KINDS[(i * 3) % h.KINDS.length], s); el.style.left = el.style.top = "0px";
      box.appendChild(streak); box.appendChild(el); (near ? L.front : L.behind).appendChild(box);
      if (!near) el.style.filter = "blur(2.2px)";
      fx.tiles.push({ box, streak }); }); };
  fx.seek = (t, L, { prog, E }) => { const on = inWin(t, fx.t0, o.until);
    fx.tiles.forEach((k, i) => { const p = prog(t, fx.t0 + i * 0.025, 0.8, E.expoOut);
      k.box.style.transform = `translateY(${(1 - p) * -240}px)`; k.box.style.opacity = on ? Math.min(1, p * 1.6) : 0;
      k.streak.style.opacity = 1 - p; }); };
  addEffect(fx); return fx;
};

// ---------- 17. FREEZE FRAME ----------
window.freezeFrame = function(o){
  const fx = { name: "Freeze frame" };
  fx.build = (L) => { fx.t0 = startOf(o); fx.hold = fx.t0 + 0.35; RIG.hold = { at: fx.hold, until: o.until };
    fx.tag = abs(document.createElement("div"), { left: (o.tagX ?? 540) + "px", top: (o.tagY ?? 260) + "px", padding: "22px 40px 22px 30px",
      background: "rgba(255,255,255,.96)", borderRadius: "999px", font: "800 60px/1 Heavy", color: "#1D1D1F", display: "flex", alignItems: "center", gap: "20px",
      boxShadow: "0 10px 30px rgba(0,0,0,.18)", opacity: 0, transformOrigin: "center", translate: "-50% 0" });
    fx.tag.innerHTML = `<svg width="46" height="46" viewBox="0 0 24 24"><rect x="5" y="4" width="4.5" height="16" rx="1.5" fill="#2f6bff"/><rect x="14.5" y="4" width="4.5" height="16" rx="1.5" fill="#2f6bff"/></svg>${o.stamp}`;
    L.behind.appendChild(fx.tag); };
  fx.seek = (t, L, { prog, E }) => { const on = inWin(t, fx.hold, o.until); const g = on ? prog(t, fx.hold, 0.25, E.inOut) : 0;
    const flt = on ? `grayscale(${g}) contrast(${1 + 0.05 * g})` : "";
    if (on) { L.room.style.filter = flt; L.me.style.filter = flt; }
    const q = on ? prog(t, fx.hold + 0.25, 0.45, E.expoOut) : 0;
    fx.tag.style.opacity = q; fx.tag.style.transform = `translateY(${(1 - q) * 24}px)`; };
  addEffect(fx); return fx;
};
