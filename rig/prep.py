#!/usr/bin/env python3
"""Step 1 of the talking-head motion rig: frames, cut-out, plate, word timings.
usage: python3 prep.py input/my-clip.mp4 [input/my-room.jpg] [--seconds N]"""
import sys, os, json, glob, subprocess, argparse, warnings
warnings.filterwarnings("ignore")
ap = argparse.ArgumentParser(); ap.add_argument("clip"); ap.add_argument("room", nargs="?")
ap.add_argument("--seconds", type=float, default=0); ap.add_argument("--fps", type=int, default=30); a = ap.parse_args()
R = os.path.dirname(os.path.abspath(__file__)); W, H, FPS = 1080, 1920, a.fps
crop = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}"
for d in ("cam", "cut"):
    os.makedirs(f"{R}/{d}", exist_ok=True)
    for f in glob.glob(f"{R}/{d}/*"): os.remove(f)
t = ["-t", str(a.seconds)] if a.seconds else []
# 1. portrait 1080x1920 @30fps JPEGs
subprocess.run(["ffmpeg", "-v", "error", "-y", *t, "-i", a.clip, "-vf", crop, "-q:v", "2", f"{R}/cam/%05d.jpg"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", *t, "-i", a.clip, "-vn", "-ac", "2", "-ar", "48000", f"{R}/audio.wav"], check=True)
frames = sorted(glob.glob(f"{R}/cam/*.jpg")); print("frames:", len(frames))
# room plate, same crop
if a.room:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.room, "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", "-q:v", "2", f"{R}/plate.jpg"], check=True)
# 2. RobustVideoMatting resnet50 (TorchScript release of the same model; torch.hub needs torchvision, which has no build for this torch)
import torch, numpy as np
from PIL import Image
torch.set_num_threads(os.cpu_count())
m = torch.jit.load(f"{R}/models/rvm_resnet50_fp32.torchscript").eval()
rec = [None] * 4
with torch.no_grad():
    for i, f in enumerate(frames):
        im = np.asarray(Image.open(f).convert("RGB"))
        x = torch.from_numpy(im).permute(2, 0, 1)[None].float() / 255
        fgr, pha, *rec = m(x, *rec, 0.25)
        a8 = (pha[0, 0].clamp(0, 1).numpy() * 255).astype(np.uint8)
        Image.fromarray(np.dstack([im, a8]), "RGBA").save(f"{R}/cut/{i+1:05d}.png", compress_level=1)
        if i % 15 == 0: print(f"matte {i+1}/{len(frames)}", flush=True)
# 3. Whisper word timestamps
from faster_whisper import WhisperModel
wm = WhisperModel("small", device="cpu", compute_type="int8")
segs, _ = wm.transcribe(f"{R}/audio.wav", word_timestamps=True)
words = [{"w": w.word.strip(), "start": round(float(w.start), 3), "end": round(float(w.end), 3)} for s in segs for w in s.words]
json.dump({"fps": FPS, "frames": len(frames), "duration": len(frames) / FPS, "plate": bool(a.room) or os.path.exists(f"{R}/plate.jpg"), "words": words}, open(f"{R}/words.json", "w"), indent=1)
print("words:", " ".join(w["w"] for w in words))
