"""Counts light/dark flashes the way the web accessibility rule does (more than 3 flashes in one second over more than a quarter of the picture is unsafe).
A flash = a pair of opposite jumps in relative luminance of 10% or more where the darker one is below .80.
python3 flash.py [--clip 3]   renders the clip (or the film) small, then reports the worst second of every shot. An estimate, not a certified test."""
import json, os, subprocess, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); clip = sys.argv[sys.argv.index("--clip") + 1] if "--clip" in sys.argv else None
P = json.load(open(os.path.join(H, "..", "production.json"))); mp4 = os.path.join(H, "..", "check", f"flash{clip or ''}.mp4")
if "--file" in sys.argv: mp4 = sys.argv[sys.argv.index("--file") + 1]
else: subprocess.run(["node", "render.js", "video", "--scale", ".25", "--crf", "12", "--out", mp4] + (["--clip", clip] if clip else []), cwd=H, check=True, stdout=subprocess.DEVNULL)
W, Hh = 72, 128
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-vf", f"scale={W}:{Hh}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
v = np.frombuffer(raw, np.uint8).reshape(-1, Hh * W, 3).astype(np.float32) / 255
lin = np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4); L = lin @ np.array([.2126, .7152, .0722], np.float32)
n, m = L.shape; ext = L[0].copy(); dirn = np.zeros(m, np.int8); T = np.zeros((n, m), bool)          # T = a qualifying jump is completed at this frame
for i in range(1, n):
    d = L[i] - ext; up = (d >= .10) & (ext < .80) & (dirn != 1); dn = (d <= -.10) & (L[i] < .80) & (dirn != -1)
    T[i] = up | dn; dirn[up] = 1; dirn[dn] = -1
    follow = ((dirn == 1) & (L[i] > ext)) | ((dirn == -1) & (L[i] < ext)) | (dirn == 0) & (np.abs(d) > 0) & False; ext = np.where(T[i] | follow, L[i], ext)
C = np.cumsum(T, 0); F = 24; bad = 0; off = (int(clip) - 1) * 15 if clip else 0
area = np.array([((C[min(i + F, n - 1)] - C[i]) > 6).mean() for i in range(n)])                      # share of the picture with more than 3 flashes (more than 6 jumps) in the second after frame i
half = np.array([((C[min(i + F, n - 1)] - C[i]) >= 6).mean() for i in range(n)])
for s in P["shots"]:
    a, b = int((s["start"] - off) * F), int((s["end"] - off) * F)
    if a < 0 or a >= n: continue
    k = a + int(np.argmax(area[a:b])); q = a + int(np.argmax(half[a:b])); st = "UNSAFE" if area[k] > .25 else "close" if half[q] > .25 else "ok"; bad += st == "UNSAFE"
    if st != "ok": print(f"shot {s['n']:2d} {st}: {area[k]*100:.0f}% of the picture flashes more than 3 times, {half[q]*100:.0f}% exactly 3 or more, in the second from t={(q if st == 'close' else k) / F + off - s['start']:.2f}")
print("unsafe shots:", bad, "| frames", n)
