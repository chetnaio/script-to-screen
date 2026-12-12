#!/usr/bin/env python3
"""Runable walkthrough reel from one spec: script beats -> recreated Runable UI (app track) + captions/prompt card/CTA
(overlay track) -> one 9:16 mp4 and a merged SFX cue sheet. No screen recording needed.

  python3 scripts/runable_reel.py spec.json OUTDIR            # scenes + stills contact sheet only (fast check)
  python3 scripts/runable_reel.py spec.json OUTDIR --render   # also render both tracks (~3.5 min) and composite

Spec fields (see examples/youtube-connect/spec.json and references/runable-reel.md):
  wps, out_len, beats[{id, line|null, do, chip?, n?, hook?, prompt?, t0?, t1?}], plugin{...}, attach{...},
  chat{title, reply[...]}, cta{word, sub}, user{...}, history[...], greeting, placeholder, account{...}
  do: proof | home | open_plugins | search_connect | oauth | connected_back | attach | type | send | output | cta
"""
import json, sys, subprocess, pathlib, argparse, shutil
HERE = pathlib.Path(__file__).resolve().parent.parent

def beats_from(spec):
    wps, t, out = spec.get('wps', 2.9), 0.4, []
    for b in spec['beats']:
        d = spec.get('out_len', 4.0) if not b.get('line') else max(1.0, len(b['line'].split()) / wps)
        t0, t1 = b.get('t0', round(t, 2)), b.get('t1', round(t + d, 2))   # t0/t1 from real VO word timings win
        out.append(dict(b, t0=t0, t1=t1)); t = t1 + 0.15
    total = round(out[-1]['t1'] + 0.45, 2) if spec['beats'][-1].get('t1') is None else out[-1]['t1']
    out[-1]['t1'] = total
    return out, total

def overlay(spec, B, total):
    S = {"template": "reel_overlay", "canvas": {"w": 1080, "h": 1920}, "bg": "#0e0e12", "duration": total,
         "slots": [], "chips": [], "rings": [], "blurs": [], "hooks": [], "vo": []}
    pl = []
    for b in B:
        if b.get('line'): S["vo"].append({"t0": b['t0'], "t1": b['t1'], "text": b['line']})
        if b.get('hook'): S["hooks"].append({"t0": b['t0'], "t1": b['t1'], "text": b['hook']})
        if b.get('chip'): S["chips"].append({"t0": b['t0'], "t1": b['t1'], "n": b.get('n', ''), "text": b['chip']})
        if b.get('prompt'):   # same cps as the composer typing in the app track, so card and app type together
            pl.append({"at": round(b['t0'] + 0.25, 2), "text": b['prompt'], "cps": round(len(b['prompt']) / max(1.2, b['t1'] - b['t0'] - 0.7), 2)})
    if pl:
        send = next((b for b in B if b['do'] == 'send'), B[-1])
        S["prompt"] = {"t0": next(b for b in B if b.get('prompt'))['t0'], "t1": send['t1'], "lines": pl}
    c = spec.get('cta')
    if c: S["cta"] = {"t0": round(total - c.get('hold', 2.0), 2), "t1": total, "word": c['word'], "sub": c.get('sub', ''), "avatar": spec.get('user', {}).get('initial', 'C')}
    return S

def app(spec, B, total, ov):
    by = {}
    for b in B: by.setdefault(b['do'], b)
    g = lambda k: (by[k]['t0'], by[k]['t1']) if k in by else None
    P = (ov.get('prompt') or {}).get('lines', [])
    pg, sc, oa, cb, at, sd, op = g('open_plugins'), g('search_connect'), g('oauth'), g('connected_back'), g('attach'), g('send'), g('output')
    first_ui = next(b['t0'] for b in B if b['do'] not in ('proof',))
    plug = spec.get('plugin', {})
    tid = plug.get('target', 'yt')
    t_plug = pg[0] + 1.25
    t_back = cb[1] - 0.6
    t_send = sd[0] + 0.6
    stream = (op[0] - 0.6, op[1] - 0.4) if op else (t_send + 0.5, total - 2.5)
    plus_at = sc[1] - 0.45
    connected_at = (oa[1] - 0.5) if oa else plus_at + 0.9
    S = {"template": "runable_app", "canvas": {"w": 1080, "h": 1920}, "bg": "#0e0e12", "duration": total, "deviceRadius": 18,
         "user": spec.get('user', {"name": "Chetna Sharma", "initial": "C", "avatarBg": "#3b5bdb"}),
         "greeting": spec.get('greeting', "Good evening, Chetna"), "model": spec.get('model', "Fable 5.2"),
         "history": spec.get('history', []), "placeholder": spec.get('placeholder', ""),
         "screens": ([{"t": 0, "s": "chat", "freeze": total}] if 'proof' in by else []) + [
            {"t": first_ui - 0.1, "s": "home"}, {"t": t_plug + 0.12, "s": "plugins"},
            {"t": t_back + 0.12, "s": "home", "placeholder": ""}, {"t": t_send + 0.15, "s": "chat"}],
         "plugins": {"search": {"at": sc[0] - 0.05, "text": plug.get('search', 'YouTube'), "cps": 13}, "hover_at": sc[0] + 0.7,
                     "plus_at": plus_at, "connected_at": connected_at, "target": tid,
                     **({"results": plug['results']} if plug.get('results') else {})},
         "toast": {"t0": connected_at + 0.1, "t1": t_back - 0.1, "text": plug.get('toast', f"{plug.get('name', 'YouTube')} connected")},
         "chat": dict(spec.get('chat', {}), user="\n".join(p['text'] for p in P), attach=spec.get('attach'),
                      stream=list(stream), workLabel="Writing", doneLabel="Done"),
    }
    if oa:
        S["oauthApp"] = plug.get('oauthApp', 'Social Media Connector')
        S["google"] = {"open_at": sc[1] - 0.05, "account_at": oa[0] + 0.85, "consent_at": oa[0] + 1.3, "selectall_at": oa[0] + 2.15,
                       "continue_at": oa[1] - 1.15, "close_at": oa[1] - 0.6, "account": spec.get('account', {}),
                       "scopeIcon": plug.get('scopeIcon', 'youtube'), **({"scopes": plug['scopes']} if plug.get('scopes') else {})}
    home = {"after": t_back, "typing": [{"at": p['at'], "text": p['text'], "cps": p['cps']} for p in P], "send_at": t_send}
    if at and spec.get('attach'):
        home["attach"] = dict(spec['attach'], drag0=at[0] + 0.05, drop=at[1] - 0.3, upload=0.8)
    S["home"] = home
    cur = [{"t": pg[0] - 0.2, "x": 760, "y": 560, "o": 0}, {"t": pg[0], "x": 760, "y": 560},
           {"t": t_plug - 0.05, "target": "nav:plugins", "dx": -40}, {"t": t_plug, "target": "nav:plugins", "dx": -40, "click": True},
           {"t": sc[0] - 0.4, "target": "pl:search", "dx": -380}, {"t": sc[0] - 0.25, "target": "pl:search", "dx": -380, "click": True},
           {"t": sc[0] + 0.7, "x": 900, "y": 450},
           {"t": plus_at - 0.12, "target": f"pl:{tid}:plus"}, {"t": plus_at, "target": f"pl:{tid}:plus", "click": True}]
    if oa:
        G = S["google"]
        for k, tg, dx in (("account_at", "g:account", -80), ("selectall_at", "g:selectall", 0), ("continue_at", "g:continue", 0)):
            cur += [{"t": G[k] - 0.15, "target": tg, "dx": dx}, {"t": G[k], "target": tg, "dx": dx, "click": True}]
    cur += [{"t": connected_at + 0.6, "x": 1010, "y": 500},
            {"t": t_back - 0.15, "target": "nav:newtask", "dx": -40}, {"t": t_back, "target": "nav:newtask", "dx": -40, "click": True}]
    if at:
        cur += [{"t": at[0] - 0.05, "x": 1230, "y": 760}, {"t": at[0] + 0.15, "x": 1180, "y": 700}, {"t": at[1] - 0.3, "x": 820, "y": 360}]
    if P:
        cur += [{"t": P[0]['at'] - 0.2, "x": 840, "y": 380}, {"t": P[0]['at'] + 0.1, "x": 860, "y": 400, "o": 0}]
    cur += [{"t": sd[0] - 0.2, "x": 1060, "y": 600, "o": 0}, {"t": sd[0], "x": 1060, "y": 600},
            {"t": t_send - 0.12, "target": "home:send"}, {"t": t_send, "target": "home:send", "click": True},
            {"t": t_send + 0.4, "x": 1100, "y": 560, "o": 0}]
    S["cursor"] = sorted(cur, key=lambda k: k['t'])
    # camera: x,y = device point at canvas centre, z over fit (1080/1440). Chat column 720 wide -> z<=1.9 keeps margins.
    c = []
    cam = lambda t, x, y, z: c.append({"t": round(t, 2), "x": x, "y": y, "z": z})
    if 'proof' in by: cam(0, 850, 430, 1.88); cam(by['proof']['t1'], 850, 450, 1.9)
    cam(first_ui - 0.12, 850, 380, 2.0); cam(pg[0] - 0.1, 850, 390, 2.1)
    cam(pg[0] + 0.4, 365, 300, 2.0); cam(t_plug + 0.1, 365, 300, 2.05)
    cam(sc[0] - 0.1, 640, 260, 2.0); cam(sc[0] + 0.6, 640, 330, 2.05); cam(plus_at - 0.1, 660, 420, 2.1)
    if oa: cam(sc[1] + 0.2, 850, 405, 2.4); cam(oa[1] - 0.6, 850, 410, 2.45)
    cam(connected_at + 0.3, 640, 430, 2.1); cam(t_back - 0.5, 560, 420, 2.0)
    cam(t_back + 0.15, 850, 560, 2.12); cam(t_send - 0.05, 850, 600, 2.12)
    cam(t_send + 0.2, 850, 450, 1.88); cam(total, 850, 460, 1.9)
    S["camera"] = sorted(c, key=lambda k: k['t'])
    Y, R = "#ffe14a", "#ff0033"
    S["callouts"] = [
        {"t0": pg[0] + 0.45, "t1": t_plug + 0.1, "target": "nav:plugins", "color": Y, "stroke": 4, "pad": 4},
        {"t0": sc[0] + 0.9, "t1": plus_at + 0.05, "target": f"pl:{tid}:card", "color": Y, "stroke": 4, "pad": 5, "radius": 20},
        {"t0": connected_at + 0.1, "t1": t_back - 0.3, "target": f"pl:{tid}:plus", "color": Y, "stroke": 4, "pad": 8, "radius": 18},
        {"t0": sd[0] + 0.1, "t1": t_send + 0.1, "target": "home:send", "color": Y, "stroke": 4, "pad": 6, "radius": 26}]
    for i, cid in enumerate(spec.get('highlight', [])):   # reply block ids to box once streamed, first yellow then red
        S["callouts"].append({"t0": stream[0] + 0.9 + i * 1.1, "t1": total - 2.1, "target": f"out:{cid}", "color": Y if i == 0 else R, "stroke": 4, "pad": 8, "radius": 12})
    return S

def run(cmd): print('$', ' '.join(map(str, cmd))); subprocess.run(cmd, check=True)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('spec'); ap.add_argument('out'); ap.add_argument('--render', action='store_true'); ap.add_argument('--fps', default='30')
    a = ap.parse_args()
    spec_p = pathlib.Path(a.spec).resolve(); spec = json.loads(spec_p.read_text())
    out = pathlib.Path(a.out).expanduser().resolve(); out.mkdir(parents=True, exist_ok=True)
    B, total = beats_from(spec)
    ov = overlay(spec, B, total); ap_ = app(spec, B, total, ov)
    so, sa = out / 'scene_overlay.json', out / 'scene_app.json'
    so.write_text(json.dumps(ov, indent=1, ensure_ascii=False)); sa.write_text(json.dumps(ap_, indent=1, ensure_ascii=False))
    (out / 'beats.json').write_text(json.dumps({"total": total, "beats": [{k: b.get(k) for k in ('id', 'do', 't0', 't1', 'line')} for b in B]}, indent=1, ensure_ascii=False))
    R = str(HERE / 'scripts' / 'render.py')
    # check stills: the middle of every beat, app + overlay composited, tiled 6 across
    mids = [round((b['t0'] + b['t1']) / 2, 2) for b in B]
    st = out / 'stills'; st.mkdir(exist_ok=True)
    run(['python3', R, sa, st / 'a.png', '--still', ','.join(map(str, mids))])
    run(['python3', R, so, st / 'o.png', '--still', ','.join(map(str, mids)), '--alpha'])
    tiles = []
    for m in mids:
        f = st / f'c_{m:.2f}.png'
        run(['ffmpeg', '-loglevel', 'error', '-y', '-i', st / f'a_{m:.2f}.png', '-i', st / f'o_{m:.2f}.png', '-filter_complex', '[0][1]overlay,scale=270:-1', f]); tiles.append(f)
    n = len(tiles); cols = 7; rows = (n + cols - 1) // cols
    lay = '|'.join(f'{(i % cols) * 270}_{(i // cols) * 480}' for i in range(n))
    run(['ffmpeg', '-loglevel', 'error', '-y', *sum([['-i', t] for t in tiles], []), '-filter_complex', f'xstack=inputs={n}:layout={lay}:fill=black', out / 'contact.png'])
    print('contact sheet:', out / 'contact.png', '| beats:', ', '.join(f"{b['id']} {b['t0']}-{b['t1']}" for b in B))
    if not a.render: return
    pa = subprocess.Popen(['python3', R, sa, out / 'app.mp4', '--fps', a.fps])
    po = subprocess.Popen(['python3', R, so, out / 'overlay.mov', '--fps', a.fps, '--alpha'])
    assert pa.wait() == 0 and po.wait() == 0, 'render failed'
    name = spec.get('name', 'reel')
    run(['ffmpeg', '-loglevel', 'error', '-y', '-i', out / 'app.mp4', '-i', out / 'overlay.mov', '-filter_complex', '[0][1]overlay=format=auto,format=yuv420p',
         '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-movflags', '+faststart', out / f'{name}.mp4'])
    cue = lambda f: (lambda x: x.get('cues', x) if isinstance(x, dict) else x)(json.loads((out / f).read_text()))
    cues = sorted([dict(k, track='app') for k in cue('app.cues.json')] + [dict(k, track='overlay') for k in cue('overlay.cues.json')], key=lambda k: k['t'])
    (out / f'{name}.cues.json').write_text(json.dumps({"video": f"{name}.mp4", "duration": total, "cues": cues}, indent=1))
    print('done:', out / f'{name}.mp4')

if __name__ == '__main__': main()
