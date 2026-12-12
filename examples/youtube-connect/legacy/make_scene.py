#!/usr/bin/env python3
"""Turn the script below into the overlay scene + screenplay.md. Times are estimates at WPS words a second;
replace with real word timings from the voiceover once recorded (same beat ids)."""
import json, re
WPS = 2.9
# id, spoken line (as written), real recording to capture, on-screen overlay
B = [
 ("hook", "YouTube just got killed, so you can now connect runnable to YouTube and it runs your channel for you.",
  "Proof first: the finished output in the Runable chat (SEO title, 3 hooks, description), slow push-in", {"hook": "Connect Runable\nto YouTube"}),
 ("setup", "It takes about 30 seconds to set up, so let me show you.",
  "Runable home screen, cursor idle; real stopwatch from the recording starts here", {"chip": ("", "30-second setup")}),
 ("s1", "First, open runnable and go to plugins.",
  "Runable sidebar, click Plugins", {"chip": ("1", "Open Runable → Plugins"), "ring": ("Plugins", 70, 820, 420, 110)}),
 ("s2", "Search YouTube and click connect.",
  "Plugins page: type YouTube in search, click Connect on the YouTube card", {"chip": ("2", "Search YouTube → Connect"), "ring": ("Connect", 640, 900, 340, 120)}),
 ("s3", "Sign in with the channel you want to run and approve it.",
  "Google sign-in: pick the channel account, then the consent screen, click Allow. Email address blurred", {"chip": ("3", "Sign in → Approve"), "blur": (140, 760, 800, 90)}),
 ("s4", "Once it says connected, go back to the chat.",
  "Plugins page shows YouTube: Connected, then click back to the chat", {"chip": ("4", "Connected ✓ → back to chat"), "ring": ("Connected", 600, 880, 380, 110)}),
 ("fun", "Now the fun part.",
  "New chat, video file dragged in (attached chip visible)", {"chip": ("", "Now the fun part")}),
 ("p1", "Type: write an SEO title for this video, under 60 characters, with the main keyword first.",
  "Chat input: typing prompt line 1", {"prompt": "Write an SEO title for this video, under 60 characters, with the main keyword first."}),
 ("p2", "Then: give me three hooks for the first 3 seconds.",
  "Chat input: typing prompt line 2", {"prompt": "Give me three hooks for the first 3 seconds."}),
 ("p3", "Pick the strongest one and write the description.",
  "Chat input: typing prompt line 3", {"prompt": "Pick the strongest one and write the description."}),
 ("send", "Hit send and watch it do it.",
  "Click send, reply starts streaming", {"chip": ("", "Hit send"), "ring": ("Send", 860, 1340, 150, 120)}),
 ("output", None,
  "The real reply, sped up 2-3x: title (char count shown), the 3 hooks with the picked one highlighted, the description scrolling. No voice, music + typing SFX", {"chip": ("", "The output")}),
 ("cta", "Just comment YOUTUBE and I'll share the full step-by-step guide with you.",
  "Last frame of the output held under the CTA card", {}),
]
OUT_LEN = 4.0
t = 0.4; beats = []
for bid, line, rec, ov in B:
    d = OUT_LEN if line is None else max(1.0, len(line.split()) / WPS)
    beats.append(dict(id=bid, line=line, rec=rec, ov=ov, t0=round(t, 2), t1=round(t + d, 2))); t += d + 0.15
total = round(t + 0.3, 2)
for b in beats:
    if b['id'] == 'cta': b['t1'] = total
S = {"template": "reel_overlay", "canvas": {"w": 1080, "h": 1920}, "bg": "#0e0e12", "duration": total,
     "slots": [], "chips": [], "rings": [], "blurs": [], "hooks": [], "vo": []}
pl = []
for b in beats:
    S["slots"].append({"t0": b['t0'] - (0.4 if b['id'] == 'hook' else 0.15), "t1": b['t1'] + 0.15, "label": b['id'].upper(), "sub": b['rec']})
    if b['line']: S["vo"].append({"t0": b['t0'], "t1": b['t1'], "text": b['line']})
    o = b['ov']
    if 'hook' in o: S["hooks"].append({"t0": b['t0'], "t1": b['t1'], "text": o['hook']})
    if 'chip' in o: S["chips"].append({"t0": b['t0'], "t1": b['t1'], "n": o['chip'][0], "text": o['chip'][1]})
    if False and 'ring' in o:
        l, x, y, w, h = o['ring']; S["rings"].append({"id": b['id'], "t0": b['t0'] + 0.5, "t1": b['t1'], "label": l, "x": x, "y": y, "w": w, "h": h})
    if False and 'blur' in o:
        x, y, w, h = o['blur']; S["blurs"].append({"t0": b['t0'], "t1": b['t1'], "x": x, "y": y, "w": w, "h": h})
    # same timing as the typing in the app track (runable_app), so the card and the composer type together
    if 'prompt' in o: pl.append({"at": round(b['t0'] + 0.25, 2), "text": o['prompt'], "cps": round(len(o['prompt']) / max(1.2, b['t1'] - b['t0'] - 0.7), 2)})
pb = [b for b in beats if 'prompt' in b['ov']]
S["prompt"] = {"t0": pb[0]['t0'], "t1": next(b for b in beats if b['id'] == 'send')['t1'], "lines": pl}
cta = next(b for b in beats if b['id'] == 'cta')
S["cta"] = {"t0": round(total - 2.0, 2), "t1": total, "word": "YOUTUBE", "sub": "and I'll send you the full step-by-step guide", "avatar": "C"}
json.dump(S, open('scene_overlay.json', 'w'), indent=1, ensure_ascii=False)
json.dump({"beats": [{k: b[k] for k in ('id', 't0', 't1', 'line', 'rec')} for b in beats], "total": total}, open('beats.json', 'w'), indent=1, ensure_ascii=False)
print(total); [print(b['id'], b['t0'], b['t1']) for b in beats]
