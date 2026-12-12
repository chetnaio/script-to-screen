// Render the rig with Puppeteer: N screenshots per frame over half the frame time, blended with ffmpeg tmix.
// node render.mjs --out out/test.mp4 [--start 0] [--end 3] [--check red] [--still 1.5] [--sub 4]
import puppeteer from "puppeteer-core";
import fs from "node:fs"; import path from "node:path"; import { execFileSync } from "node:child_process";
const R = path.dirname(new URL(import.meta.url).pathname);
const arg = (k, d) => { const i = process.argv.indexOf("--" + k); return i > 0 ? process.argv[i + 1] : d; };
const META = JSON.parse(fs.readFileSync(path.resolve(R, arg("meta", "words.json")), "utf8"));
const FPS = META.fps, SUB = +arg("sub", 4);
const start = +arg("start", 0), end = +arg("end", META.duration), out = path.resolve(arg("out", "out/test.mp4"));
const check = arg("check", ""), still = arg("still", "");
const chrome = fs.readdirSync(path.join(process.env.HOME, ".cache/ms-playwright")).filter(d => /^chromium-\d+$/.test(d)).sort().pop();
const exe = path.join(process.env.HOME, ".cache/ms-playwright", chrome, "chrome-linux64/chrome");

const b = await puppeteer.launch({ executablePath: exe, args: ["--no-sandbox", "--allow-file-access-from-files", "--force-device-scale-factor=1"] });
const p = await b.newPage();
await p.setViewport({ width: 1080, height: 1920 });
p.on("pageerror", e => { console.error("[pageerror]", e.message); process.exitCode = 1; });
await p.evaluateOnNewDocument(m => { window.__META = m; }, META);
await p.goto("file://" + path.join(R, "rig.html") + (check ? "?check=" + check : ""), { waitUntil: "load" });
await p.evaluate(async () => { await document.fonts.load("800 88px Heavy"); await document.fonts.ready; });
const shot = async (t, file) => { await p.evaluate(t => window.seek(t), t); await p.screenshot({ path: file, type: file.endsWith(".png") ? "png" : "jpeg", quality: file.endsWith(".png") ? undefined : 92 }); };

if (still) {
  for (const s of still.split(",")) { const f = out.replace(/\.\w+$/, `_${(+s).toFixed(2)}.png`); await shot(+s, f); console.log("still", f); }
  await b.close(); process.exit();
}
const tmp = fs.mkdtempSync("/tmp/rig-"); const n = Math.round((end - start) * FPS);
for (let i = 0; i < n; i++) {
  for (let k = 0; k < SUB; k++) await shot(start + i / FPS + (k * 0.5) / (FPS * SUB), path.join(tmp, String(i * SUB + k).padStart(6, "0") + ".jpg"));
  if (i % 15 === 0) console.log(`frame ${i + 1}/${n}`);
}
await b.close();
fs.mkdirSync(path.dirname(out), { recursive: true });
const vf = SUB > 1 ? `tmix=frames=${SUB},select='eq(mod(n\\,${SUB})\\,${SUB - 1})',setpts=N/${FPS}/TB` : `setpts=N/${FPS}/TB`;
execFileSync("ffmpeg", ["-v", "error", "-y", "-framerate", String(FPS * SUB), "-i", path.join(tmp, "%06d.jpg"),
  "-ss", String(start), "-t", String(end - start), "-i", path.join(R, "audio.wav"),
  "-vf", vf, "-r", String(FPS), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "aac", "-b:a", "192k", "-shortest", out], { stdio: "inherit" });
fs.rmSync(tmp, { recursive: true, force: true });
console.log("rendered", out, n, "frames x", SUB, "subframes");
