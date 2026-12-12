#!/usr/bin/env python3
"""Lay sound effects on a rendered clip from its cue sheet.

  sfx_mix.py clip.mp4 clip.cues.json out.mp4 [--keep-audio] [--gain 1.0]

Each cue {"t": seconds, "type": ...} gets the sound in MAP. Cues of the same sound closer than
0.06 s are merged. --keep-audio mixes the clip's own audio (a voice) under the effects.
"""
import json, sys, subprocess, pathlib, argparse
SFX = pathlib.Path(__file__).resolve().parent.parent / "templates/assets/sfx"
MAP = {  # type: (file, volume, offset seconds)
  # No whoosh or swipe sound: Chetna does not want it (9 Dec 2026). Transitions stay silent.
  "whoosh": None, "whip": None, "dim": None,
  "hook_slam": ("sfx_pop.mp3", 0.7, 0), "chip_pop": ("pop.wav", 0.45, 0), "drop": ("pop.wav", 0.55, 0),
  "click": ("sfx_click.mp3", 0.7, 0), "success": ("confirm.wav", 0.45, 0), "cta": ("confirm.wav", 0.6, 0),
  "typing_start": ("ticks.wav", 0.35, 0), "stream_start": ("ticks.wav", 0.22, 0), "tick": ("tick-single.wav", 0.6, 0),
  "freeze": ("sfx_click.mp3", 0.9, 0),
}
ap = argparse.ArgumentParser(); ap.add_argument("clip"); ap.add_argument("cues"); ap.add_argument("out")
ap.add_argument("--keep-audio", action="store_true"); ap.add_argument("--gain", type=float, default=1.0); a = ap.parse_args()
cues = json.load(open(a.cues))["cues"]; last = {}; ins = []; parts = []
dur = subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",a.clip]).decode().strip()
# input 0 = clip, input 1 = bed (the clip's own audio, or silence), inputs 2.. = sounds
bed = [] if a.keep_audio else ["-f","lavfi","-t",dur,"-i","anullsrc=r=48000:cl=stereo"]
for c in sorted(cues, key=lambda c: c["t"]):
    if c["type"] not in MAP: print("no sound for", c["type"]); continue
    if MAP[c["type"]] is None: continue
    f, vol, off = MAP[c["type"]]
    if c["t"] - last.get(f, -9) < 0.06: continue
    last[f] = c["t"]; ins += ["-i", str(SFX / f)]
    k = len(ins) // 2 + 1; ms = max(0, int((c["t"] + off) * 1000))
    parts.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={vol * a.gain:.2f},adelay={ms}|{ms}[s{k}]")
src = "0:a" if a.keep_audio else "1:a"
if a.keep_audio: ins = ["-f","lavfi","-t","0.01","-i","anullsrc=r=48000:cl=stereo"] + ins  # placeholder keeps indexes
else: ins = bed + ins
labels = "".join(f"[s{i}]" for i in range(2, len(parts) + 2))
fc = f"[{src}]aresample=48000,aformat=channel_layouts=stereo[bed];" + ";".join(parts) + \
     f";[bed]{labels}amix=inputs={len(parts)+1}:normalize=0:duration=first,alimiter=limit=0.95[a]"
cmd = ["ffmpeg","-v","error","-y","-i",a.clip] + ins + ["-filter_complex",fc,"-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k",a.out]
subprocess.run(cmd, check=True); print(a.out, len(parts), "sounds")
