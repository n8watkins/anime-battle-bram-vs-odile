"""Cuts the WRONG ISLAND animatic: storyboard frames + camera moves + captions + temp track.
Usage: python3 animatic.py            -> renders all six clips in parallel and joins them
       python3 animatic.py --clip 3   -> renders one clip only
       python3 animatic.py --still 4  -> saves one mid-shot frame per shot of that clip for a quick look
Frames are read from ../frames/01.jpg ... 30.jpg (9:16). A missing frame becomes a plain card, so timing can be tested early.
"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
P = json.load(open(os.path.join(ROOT, "production.json")))
W, H, FPS = 720, 1280, 24
SHOTS = {s["n"]: s for s in P["shots"]}
FD = "/usr/share/fonts/opentype/inter/"
def font(size, name="InterDisplay-Bold.otf"): return ImageFont.truetype(FD + name, size)
F_CAP, F_WHO, F_MOVE, F_TITLE, F_END = font(38, "Inter-Bold.otf"), font(24, "Inter-SemiBoldItalic.otf"), font(54), font(148), font(66)
COL = {"Kajiro": (255, 176, 46), "Vesna": (176, 212, 255), "Pip": (255, 232, 170), "Auntie Bo": (236, 170, 214)}
ORANGE, INK, CREAM = (240, 146, 18), (16, 14, 18), (255, 243, 214)

ease = lambda x: x * x * (3 - 2 * x)
def lerp(a, b, x): return a + (b - a) * x

# camera per shot: (zoom0, x0, y0) -> (zoom1, x1, y1); x and y are the centre of the view, 0..1. shake = [(time, strength)]
CAM = {
    1: ((1.04, .5, .58), (1.30, .5, .74)), 2: ((1.10, .5, .5), (1.13, .5, .5)), 3: ((1.02, .5, .5), (1.02, .5, .5)),
    4: ((1.22, .5, .64), (1.04, .5, .5)), 5: ((1.75, .5, .86), (1.02, .5, .5)), 6: ((1.05, .5, .5), (1.42, .5, .34)),
    7: ((1.03, .5, .5), (1.34, .5, .42)), 8: ((1.5, .5, .45), (1.08, .5, .48)), 9: ((1.12, .5, .45), (1.34, .5, .40)),
    10: ((1.02, .5, .5), (1.5, .5, .42)), 11: ((1.05, .5, .5), (1.18, .5, .5)), 12: ((1.35, .5, .72), (1.04, .5, .5)),
    13: ((1.7, .5, .84), (1.45, .5, .26)), 14: ((1.45, .5, .5), (1.05, .5, .5)), 15: ((1.08, .42, .45), (1.3, .6, .52)),
    16: ((1.45, .5, .82), (1.03, .5, .5)), 17: ((1.02, .5, .5), (1.22, .56, .5)), 18: ((1.3, .5, .66), (1.06, .5, .5)),
    19: ((1.32, .5, .6), (1.03, .5, .5)), 20: ((1.4, .5, .55), (1.06, .5, .5)), 21: ((1.5, .3, .62), (1.2, .68, .42)),
    22: ((1.6, .5, .88), (1.02, .5, .5)), 23: ((1.1, .5, .42), (1.2, .5, .40)), 24: ((1.9, .5, .62), (1.02, .5, .5)),
    25: ((1.7, .5, .86), (1.5, .5, .22)), 26: ((1.25, .5, .5), (1.03, .5, .5)), 27: ((1.35, .5, .5), (1.04, .5, .5)),
    28: ((1.35, .5, .74), (1.03, .5, .5)), 29: ((1.03, .5, .5), (1.09, .5, .52)), 30: ((1.04, .5, .58), (1.30, .5, .74)),
}
SHAKE = {4: [(2.15, 26)], 8: [(.05, 20)], 9: [(1.2, 7)], 12: [(.3, 22)], 13: [(.6, 10), (1.7, 13), (2.8, 17)], 14: [(.35, 30)], 17: [(0, 30), (1.55, 34)],
         18: [(.15, 24)], 20: [(.55, 16), (1.5, 12)], 21: [(1.0, 10), (1.28, 12), (1.56, 14), (2.1, 10), (2.6, 10), (3.1, 12)], 22: [(.1, 12)], 27: [(0, 44)]}
FLASH = {3: [(0, ORANGE, 3)], 4: [(2.15, CREAM, 3)], 8: [(.04, (255, 255, 255), 3)], 11: [(.25, (255, 255, 255), 2), (.58, (255, 255, 255), 2), (.91, (255, 255, 255), 2)],
         14: [(.35, (255, 255, 255), 3)], 17: [(0, (255, 255, 255), 2)], 20: [(1.5, (255, 214, 150), 4)], 21: [(2.1, (255, 214, 150), 3), (2.6, (255, 190, 190), 3), (3.1, (190, 240, 235), 3)],
         27: [(0, (255, 255, 255), 2)], 28: [(0, (255, 236, 190), 12)]}


def load(n):
    for ext in ("jpg", "png", "webp"):
        f = os.path.join(ROOT, "frames", f"{n:02d}.{ext}")
        if os.path.exists(f):
            im = Image.open(f).convert("RGB"); k = max(W * 1.35 / im.width, H * 1.35 / im.height)
            im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
            l, t = (im.width - round(W * 1.35)) // 2, (im.height - round(H * 1.35)) // 2
            return im.crop((l, t, l + round(W * 1.35), t + round(H * 1.35)))
    im = Image.new("RGB", (round(W * 1.35), round(H * 1.35)), (34, 38, 62) if n % 2 else (44, 50, 78)); d = ImageDraw.Draw(im)
    d.text((im.width / 2, im.height / 2), f"{n}\n{SHOTS[n]['name']}", font=font(60), fill=(200, 210, 235), anchor="mm", align="center"); return im


def view(im, z, cx, cy, dx=0, dy=0):
    w, h = im.width / z, im.height / z
    x = min(max(cx * im.width - w / 2 + dx, 0), im.width - w); y = min(max(cy * im.height - h / 2 + dy, 0), im.height - h)
    return im.resize((W, H), Image.BILINEAR, box=(x, y, x + w, y + h))


def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    return lines + [cur]


def caption(im, who, text):
    d = ImageDraw.Draw(im); lines = wrap(d, text, F_CAP, W - 150); y = H - 250 - 48 * (len(lines) - 1)
    d.text((W / 2, y - 40), who, font=F_WHO, fill=COL[who], anchor="mm", stroke_width=3, stroke_fill=INK)
    for i, l in enumerate(lines): d.text((W / 2, y + i * 48), l, font=F_CAP, fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=INK)


def speech_times(s):
    """spread the lines of a shot: each needs about words/2.6 seconds, with a breath between speakers"""
    need = [max(.7, len(t.split()) / 2.6) for _, t in s["line"]]
    if not need: return []
    gap = .15; total = sum(need) + gap * (len(need) - 1); at = max(.12, min(s["d"] * .22, s["d"] - total - .1)); out = []
    for (w, t), n in zip(s["line"], need): out.append((at, min(s["d"], at + n + .12), w, t)); at += n + gap
    return out


def render_shot(n, emit, only=None):
    s = SHOTS[n]; im = load(n); (z0, x0, y0), (z1, x1, y1) = CAM[n]; frames = round(s["d"] * FPS); rng = np.random.default_rng(n); says = speech_times(s)
    for i in range(frames):
        if only is not None and i != only: continue
        t = i / FPS; u = ease(min(1, i / max(1, frames - 1)))
        if n in (8, 14, 27, 12): u = 1 - (1 - i / max(1, frames - 1)) ** 4                 # impacts settle fast
        if n in (13, 25): u = i / max(1, frames - 1)
        z, cx, cy = lerp(z0, z1, u), lerp(x0, x1, u), lerp(y0, y1, u); dx = dy = 0
        for at, k in SHAKE.get(n, []):
            if t >= at: a = k * math.exp(-(t - at) * 6.5); dx += rng.uniform(-a, a); dy += rng.uniform(-a, a)
        fr = view(im, max(1.0, z), cx, cy, dx, dy)
        if n == 4 and t > 1.35:                                                            # the giant slides apart, late
            k = min(1, (t - 1.35) / .8) ** 2; off = int(k * 46); top = int(H * .60)
            half = fr.crop((W // 2, 0, W, top)); fr.paste(ORANGE, (W // 2, 0, W, min(off, top))); fr.paste(half, (W // 2, off)) if off < top else None
            ImageDraw.Draw(fr).line((W // 2, 0, W // 2, top), fill=CREAM, width=2 + int(5 * k))
        if n == 11:                                                                        # hairlines appear first
            d = ImageDraw.Draw(fr)
            for q, (a, b) in enumerate((((0, H * .30), (W, H * .55)), ((0, H * .68), (W, H * .40)), ((W * .22, 0), (W * .74, H)))):
                if .25 + q * .33 <= t < 2.05: d.line((*a, *b), fill=(255, 255, 255), width=3)
        if n == 15 and t > 2.6: fr = Image.blend(fr, Image.new("RGB", (W, H)), min(1, (t - 2.6) / .85))
        if n == 16: fr = Image.blend(Image.new("RGB", (W, H)), fr, min(1, max(0, (t - .3) / 1.6)))
        if n == 23 and t < .25: fr = ImageChops.add(fr, Image.new("RGB", (W, H), (30, 44, 70)))
        if n == 25: fr = Image.blend(fr, view(im, max(1.0, z), cx, min(1, cy + .035)), .35)
        for at, c, k in FLASH.get(n, []):
            j = i - round(at * FPS)
            if 0 <= j < k: fr = Image.blend(fr, Image.new("RGB", (W, H), c), (1 - j / k) * .92)
        if n == 27 and i in (2, 3, 6, 7): fr = ImageChops.invert(fr)
        d = ImageDraw.Draw(fr)
        if n == 4 and t > 2.2:
            for k, l in enumerate(("WRONG", "ISLAND")): d.text((W / 2, 200 + k * 140), l, font=F_TITLE, fill=CREAM, anchor="mm", stroke_width=10, stroke_fill=INK)
        if n == 30 and t > .75:
            for k, l in enumerate(("Where should", "he land next?")): d.text((W / 2, 210 + k * 76), l, font=F_END, fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=INK)
        if s["move"] and n in (4, 11, 12, 18, 20, 26, 28) and .35 < t < min(s["d"] - .2, 1.75) and n != 4:
            who = "Kajiro" if n in (12, 18, 26) else "Vesna"; d.text((46, 120), s["move"], font=F_MOVE, fill=COL[who], anchor="lm", stroke_width=5, stroke_fill=INK)
        for a, b, who, text in says:
            if a <= t < b: caption(fr, who, text)
        emit(fr)


def render_clip(c):
    out = os.path.join(ROOT, "animatic", f"part{c}.mp4"); os.makedirs(os.path.dirname(out), exist_ok=True)
    p = subprocess.Popen(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for s in P["shots"]:
        if s["clip"] == c: render_shot(s["n"], lambda f: p.stdin.write(f.tobytes()))
    p.stdin.close(); assert p.wait() == 0; return out


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--clip"]: print(render_clip(int(a[1])))
    elif a[:1] == ["--still"]:
        os.makedirs(os.path.join(ROOT, "animatic", "stills"), exist_ok=True)
        for s in P["shots"]:
            if s["clip"] == int(a[1]): render_shot(s["n"], lambda f, n=s["n"]: f.save(os.path.join(ROOT, "animatic", "stills", f"{n:02d}.jpg"), quality=88), only=round(s["d"] * FPS * .62))
    else:
        jobs = [subprocess.Popen([sys.executable, __file__, "--clip", str(c["id"])]) for c in P["clips"]]
        assert all(j.wait() == 0 for j in jobs)
        lst = os.path.join(ROOT, "animatic", "parts.txt"); open(lst, "w").write("".join(f"file 'part{c['id']}.mp4'\n" for c in P["clips"]))
        final = os.path.join(ROOT, "animatic", "wrong-island-animatic.mp4")
        subprocess.check_call(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", os.path.join(ROOT, "animatic", "temp_track.wav"),
                               "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", final])
        print("wrote", final, round(os.path.getsize(final) / 1e6, 1), "MB")
