"""Temp soundtrack for the WRONG ISLAND animatic. Everything is synthesized here, so there is nothing to license.
Reads ../production.json for shot times. Run: python3 sound.py -> ../animatic/temp_track.wav
"""
import json, os, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(HERE, "..", "production.json")))
SR = 44100
TOTAL = P["seconds"]
N = int(SR * (TOTAL + 0.05))
rng = np.random.default_rng(7)
mix = np.zeros((N, 2), dtype=np.float32)   # dry
wet = np.zeros((N, 2), dtype=np.float32)   # goes to the reverb
AT = {s["n"]: s["start"] for s in P["shots"]}
END = {s["n"]: s["end"] for s in P["shots"]}


def tt(d): return np.arange(int(SR * d), dtype=np.float32) / SR


def band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    g = 1 / (1 + (np.maximum(f, 1e-3) / hi) ** 6)
    if lo > 0: g *= 1 / (1 + (lo / np.maximum(f, 1e-3)) ** 6)
    return np.fft.irfft(X * g, len(x)).astype(np.float32)


def put(sig, at, gain=1.0, pan=0.0, rev=0.25):
    i = int(at * SR)
    if i >= N or i < 0: return
    sig = sig[: N - i]
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    st = np.stack([sig * l, sig * r], 1) * gain * 1.3
    mix[i:i + len(sig)] += st
    if rev: wet[i:i + len(sig)] += st * rev


def fade(x, a=0.005, b=0.02):
    n, m = min(len(x), max(1, int(a * SR))), min(len(x), max(1, int(b * SR)))
    x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m); return x


# ---- instruments ----
def boom(d=2.4, f0=130, f1=34, dirt=2.2):
    t = tt(d); f = f1 + (f0 - f1) * np.exp(-t * 14)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.1)
    air = band(rng.standard_normal(len(t)).astype(np.float32), 30, 900) * np.exp(-t * 7) * 1.4
    return fade(np.tanh((body + air * 0.7) * dirt) * 0.8, 0.001, 0.2)


def taiko(f=78, d=0.7, hard=1.0):
    t = tt(d); fr = f * (1 + 0.9 * np.exp(-t * 38))
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 7.5)
    click = band(rng.standard_normal(len(t)).astype(np.float32), 700, 5000) * np.exp(-t * 90)
    return fade(np.tanh((s * 1.5 + click * 0.8) * hard), 0.001, 0.05)


def whoosh(d=0.8, lo=200, hi=3500, peak=0.75):
    t = tt(d); x = t / d; out = np.zeros(len(t), np.float32); noise = rng.standard_normal(len(t)).astype(np.float32)
    for k in range(5):
        c = lo * (hi / lo) ** (k / 4); w = np.exp(-((x - peak * (0.35 + 0.65 * k / 4)) ** 2) / 0.03)
        out += band(noise, c * 0.6, c * 1.5) * w
    return fade(out * 1.6, 0.02, 0.05)


def glass(f=1760, d=1.8, bright=1.0):
    t = tt(d); s = np.zeros(len(t), np.float32)
    for r, a, k in ((1, 1, 2.2), (2.76, .55 * bright, 3.6), (5.4, .3 * bright, 6), (8.93, .16 * bright, 10)):
        if f * r < SR / 2.2: s += a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k)
    return fade(s * 0.5, 0.001, 0.1)


def shatter(d=1.4, n=26):
    out = np.zeros(int(SR * (d + 1.2)), np.float32)
    for _ in range(n):
        g = glass(rng.uniform(1900, 6200), 0.7) * rng.uniform(.15, .6); i = int(abs(rng.normal(0, d / 3)) * SR)
        i = min(i, len(out) - len(g)); out[i:i + len(g)] += g
    return out * 0.6


def pluck(f=146.8, d=1.6, damp=0.496):
    n = int(SR * d); p = max(2, int(SR / f)); buf = rng.uniform(-1, 1, p).astype(np.float32)
    rows = []; got = 0
    while got < n:                                   # block Karplus-Strong
        rows.append(buf); got += p
        buf = damp * (buf + np.roll(buf, 1))
    return fade(np.concatenate(rows)[:n], 0.001, 0.1)


def pad(freqs, d, a=0.6, r=0.8, bright=1200, vib=0.0):
    t = tt(d); s = np.zeros(len(t), np.float32)
    for f in freqs:
        for det in (-0.35, 0.0, 0.4):
            ph = 2 * np.pi * (f * (1 + det / 100)) * t + vib * np.sin(2 * np.pi * 5 * t + f)
            for h in range(1, 7): s += np.sin(ph * h + det * h) / h ** 1.4
    s = band(s / (len(freqs) * 3), 40, bright)
    return fade(s, min(a, d / 2), min(r, d / 2))


def rustle(d=0.8):
    t = tt(d); n = band(rng.standard_normal(len(t)).astype(np.float32), 1500, 7500)
    k = np.interp(t, np.linspace(0, d, 28), rng.uniform(0, 1, 28) ** 2.2)
    return fade(n * k * 1.4, 0.01, 0.05)


def crack(d=0.9):
    t = tt(d); s = np.zeros(len(t), np.float32)
    for _ in range(16):
        i = int(rng.uniform(0, d * .55) * SR); m = min(len(t) - i, 2600)
        s[i:i + m] += rng.standard_normal(m).astype(np.float32) * np.exp(-np.arange(m) / 380) * rng.uniform(.3, 1)
    return fade(band(s, 300, 6000) + taiko(58, d) * .6, 0.001, 0.05)


def wind(d, level=1.0):
    t = tt(d); n = band(rng.standard_normal(len(t)).astype(np.float32), 120, 700)
    return fade(n * (0.6 + 0.4 * np.sin(2 * np.pi * 0.21 * t + 1)) * level, 0.5, 0.5)


D = dict(D2=73.42, A2=110, C3=130.8, D3=146.8, F3=174.6, G3=196, A3=220, C4=261.6, D4=293.7, E4=329.6, F4=349.2, Fs4=370,
         G4=392, A4=440, B4=493.9, D5=587.3, E5=659.3, Fs5=740, F5=698.5, A5=880, B5=987.8, D6=1174.7, E6=1318.5, F6=1396.9, Fs6=1480, A6=1760)


def his(at, g=0.5, step=.31, up=1.0):          # his theme: a rowing song, low and unhurried
    for k, n in enumerate(("D3", "F3", "G3", "D3", "A3", "G3")): put(pluck(D[n] * up), at + k * step, g, -0.3)


def hers(at, g=0.16, step=0.155):             # her theme: glass, exact
    for k, n in enumerate(("A5", "D6", "F6", "E6", "D6", "A5")): put(glass(D[n], 1.3), at + k * step, g, 0.35, 0.5)


def drums(a, b, bpm=152, g=0.5, dense=True):
    st = 60 / bpm / 4; k = 0; at = a
    pat = (1.0, 0, .35, .5, .9, 0, .5, 0, 1.0, 0, .35, .5, .8, .45, .6, .7)
    while at < b - 0.02:
        v = pat[k % 16]
        if v and (dense or v > .7): put(taiko(66 if v > .85 else 104, .5, 1 + v), at, g * v, (k % 5 - 2) * .14, .15)
        k += 1; at += st


def noise(d): return rng.standard_normal(int(SR * d)).astype(np.float32)
def hiss(d, lo=2200, hi=9000): return fade(band(noise(d), lo, hi) * np.exp(-tt(d) * 1.6 / d) * .5, .004, d * .4)     # hot steel
def slump(d=.6): return fade(band(noise(d), 90, 900) * np.exp(-tt(d) * 5) * 1.6, .03, .1)                             # something soft and heavy gives way
def clank(): return glass(620, .5, 1.6) + .5 * glass(1410, .5, 1.2)                                                  # a tin lamp
def sweep(f0, f1, d, g=.3, p=2): return fade(np.sin(2 * np.pi * np.cumsum(np.geomspace(f0, f1, int(SR * d))) / SR).astype(np.float32) * np.linspace(0, 1, int(SR * d)) ** p * g, .01, .02)


def bloom(at, root, g=.6):                    # a giant lights up from inside
    for r in (1, 1.25, 1.5, 2, 3): put(glass(root * r, 1.8, .6), at, g * .32, rng.uniform(-.5, .5), .6)
    put(boom(1.4, 120, 48, 1.5), at, g)


def bird(at, g=.14): put(fade(np.sin(2 * np.pi * (2700 + 500 * np.sin(2 * np.pi * 16 * tt(.12)) + rng.uniform(0, 700)) * tt(.12)).astype(np.float32) * .3, .01, .03), at, g, rng.uniform(-.9, .9), .4)


# ================= the cut =================
# clip 1: the fist is loud exactly while the lamp is dark
fall = band(noise(3.1), 45, 1500) * 2.4 + band(noise(3.1), 30, 160) * 2.0
fall *= np.interp(tt(3.1)[:len(fall)], [0, .5, 1.1, 1.6, 2.2, 3.1], [.75, .85, .9, 1.0, 1.05, 1.5]).astype(np.float32)
buzz = np.sin(2 * np.pi * 120 * tt(.6)) * .10 + np.sin(2 * np.pi * 240 * tt(.6)) * .05
for a, b in ((0, .5), (1.1, 1.6), (2.2, 3.05)): put(fade(fall[int(a * SR):int(b * SR)], .002, .004), a, .85, 0, 0)
for a in (.5, 1.6): put(fade(buzz.astype(np.float32), .002, .004), a, .9, -.2, 0); put(glass(2300, .12), a, .35, -.2, .05); put(rustle(.45), a + .08, .35)
put(shatter(.35, 14), 2.2, .55, -.2, .3)
put(band(noise(2.0), 30, 240) * np.linspace(.4, 1.5, int(SR * 2)).astype(np.float32), AT[2], .55, 0, .1); put(rustle(.35), AT[2] + 1.1, 1.0); put(taiko(320, .08, .8), AT[2] + 1.2, .3)
put(taiko(210, .25, 2.2), AT[3] + .02, 1.3, 0, .05)                                               # one wooden clack, then nothing
for k in range(8): put(taiko(95, .18, .6), AT[4] + .25 + k * .48, .2, 0, .05)                         # bare feet, they never stop
put(boom(3.0), AT[4] + 2.1, 1.05, 0, .5); put(crack(1.2), AT[4] + 2.1, .85); put(whoosh(1.4, 80, 2600, .3), AT[4] + 2.0, .8); put(taiko(56, 1.2, 2.4), AT[4] + 2.35, .9)
put(band(noise(.8), 70, 520)[::-1] * np.linspace(.1, 1, int(SR * .8)).astype(np.float32), AT[4] + 2.9, .9, 0, .2)
for k in range(9): put(taiko(rng.uniform(170, 330), .1, 1.2), AT[4] + 3.0 + k * .072, .2 + .03 * k, rng.uniform(-.5, .5), .15)
put(taiko(74, .5, 2.2), AT[4] + 3.66, .8, 0, .3); put(glass(880, .7, .6), AT[4] + 3.66, .3, 0, .5)
for k in range(3): put(slump(.5), AT[5] + .05 + k * .62, .28, -.3 + .3 * k, .1)                       # water on wood
put(pluck(D["D3"], .9), AT[5] + .1, .5, -.2); put(pluck(D["A2"], 1.2), AT[5] + 1.45, .55, -.2)
put(whoosh(1.5, 200, 6000, .8), AT[5] + 1.85, 1.0)
for k in range(16): put(glass(D["D5"] * 2 ** (k / 8), .5), AT[5] + 1.95 + k * .085, .15, (k % 2) - .5, .4)
put(pad([D["D2"], D["A2"], D["D3"]], 1.1, .15, .5, 700), AT[5] + 3.2, .6)

# clip 2: tension with manners
put(wind(4.2, .6), AT[6], .3); put(pad([D["D2"], D["F3"]], 4.0, .6, .4, 420), AT[6], .45)
for k in range(13): put(fade(glass(3400, .05) * .9, .001, .01), AT[6] + .2 + k * .5, .13 if k % 2 else .2, .5, .2)   # the city clock
put(glass(D["A5"], 1.6), AT[6] + 3.4, .7, .4, .6); put(whoosh(.35, 1200, 8000, .3), AT[6] + 3.38, .5, .4)
for k, n in enumerate(("D3", "F3", "G3", "A3")): put(pluck(D[n], .7), AT[7] + .05 + k * .3, .42, -.3)
put(sweep(620, 2500, 1.45, .34), AT[7] + 1.55, .6, .35, .5); put(taiko(70, .4, .8), AT[7] + 2.2, .4, .3)
put(shatter(.4, 20), AT[8], .55, .4); put(boom(1.7, 170, 44), AT[8] + .3, 1.0, 0, .5); put(glass(1174, 1.9), AT[8] + .3, .55, .2, .6); put(hiss(1.0), AT[8] + .32, .6, .1); put(whoosh(.4, 120, 1800, .4), AT[8] + 1.32, .7, -.1); put(taiko(84, .5, 2.2), AT[8] + 1.4, .75, -.1); put(slump(.5), AT[8] + 1.46, .5, .2)
put(fade(band(noise(3.0), 1800, 6500) * .16, .02, .3), AT[9], .8, .1); put(crack(.9), AT[9] + 1.35, .4); put(slump(.7), AT[9] + 1.4, .5); put(pluck(D["D3"], .9), AT[9] + 1.95, .6, -.2)
put(sweep(5200, 1500, .55, .22, .2), AT[10], .5, .1); put(hiss(.9), AT[10], .7); put(rustle(.6), AT[10] + .45, .6); put(slump(.7), AT[10] + .5, .5)
put(boom(2.0, 78, 34, 1.4), AT[10] + .9, .85); put(pad([36.7, 73.4], 2.0, 1.2, .05, 240), AT[10] + 1.0, .9); put(taiko(52, 1.0, 1.6), AT[10] + 1.7, .8); put(taiko(52, .6, 2), AT[10] + 2.35, .95)

# clip 3: the duel, both themes fight for the bar
drums(AT[11], AT[14] + .2, 152, .5); put(pad([D["D2"], D["A2"]], 9.4, .1, .2, 520), AT[11], .5); his(AT[11] + .1, .42, .2)
put(boom(1.9, 105, 38), AT[11] + .33, 1.0); put(whoosh(1.4, 60, 1500, .5), AT[11] + .4, 1.0)
for k in range(30): put(taiko(rng.uniform(120, 260), .14, .8), AT[11] + .6 + k * .055, .17, rng.uniform(-.7, .7), .1)
for k in range(5): put(glass(rng.uniform(900, 1500), .2, .5), AT[11] + .55 + k * .2, .3, rng.uniform(-.8, .8), .3)
put(glass(D["A5"], .8), AT[11] + 2.2, .45, .3, .5)
for k, x in enumerate((.35, .95, 1.55)): put(glass((1568, 1760, 2093)[k], 1.0), AT[12] + x, .6, (-.6, 0, .6)[k], .5); put(whoosh(.25, 900, 7000), AT[12] + x - .12, .5, (-.6, 0, .6)[k]); put(hiss(.5), AT[12] + x, .6, (-.6, 0, .6)[k]); put(slump(.5), AT[12] + x + .12, .6, (-.6, 0, .6)[k])
put(taiko(300, .1, 1), AT[12] + 1.95, .4, -.3); put(taiko(260, .1, 1), AT[12] + 2.08, .35, -.25); put(pad([55, 58.2], 1.0, .3, .05, 380), AT[12] + 2.0, .8, .5)
for k, x in enumerate((.06, .62)): put(taiko(88 + 14 * k, .4, 2), AT[13] + x, .85, -.25); put(slump(.4), AT[13] + x + .1, .4, -.2); put(whoosh(.3, 200, 2400), AT[13] + x + .05, .45, -.2)
put(glass(1397, .9), AT[13] + 1.40, .6, .4, .4); put(whoosh(.3, 700, 7000), AT[13] + 1.24, .6, .3); hers(AT[13] + 1.3, .12, .1)
for k, x in enumerate((1.41, 1.70, 2.00)): put(hiss(.35), AT[13] + x, .55, (.3, -.3, 0)[k]); put(taiko((230, 230, 150)[k], .2, 2), AT[13] + x, (.5, .5, .9)[k], (.3, -.3, 0)[k])
put(whoosh(.25, 200, 2600), AT[13] + 2.32, .6, -.2); put(boom(1.4, 150, 46), AT[13] + 2.50, .95); put(shatter(.5, 22), AT[13] + 2.52, .6, .3); put(clank(), AT[13] + 2.52, .6, .3); put(glass(900, .3, .5), AT[13] + 3.0, .35, .5)
put(sweep(300, 1400, .36, .3), AT[14], .8); put(boom(2.6, 160, 32, 3), AT[14] + .35, 1.05, 0, .6); put(glass(D["D6"], 1.6), AT[14] + .35, .5, .2, .6)
for k, x in enumerate((.75, 1.0, 1.32, 1.72)): put(taiko(420 - 60 * k, .1, 1.4), AT[14] + x, .6 - .1 * k, 0, .4)      # the great clock runs down
for k in range(30):                                                     # lamps going out, faster and faster
    x = 2.85 * (1 - (1 - k / 30) ** 1.8); put(glass(rng.uniform(900, 1500) * (1 - k / 60), .22, .5), AT[15] + .05 + x, .36, rng.uniform(-.9, .9), .3); put(taiko(150, .1, .8), AT[15] + .05 + x, .24, 0, .1)
for k in range(5): put(shatter(.05, 3), AT[15] + .4 + k * .48, .5, .5, .2)
for k in range(5): put(taiko(120, .12, 1.4), AT[15] + 3.05 + k * .13, .3, rng.uniform(-.8, .8), .2)

# clip 4: one low voice for every ring, then the ambush
for k in range(18):
    x = .15 if k == 0 else 1.0 + .06 * k if k < 4 else 1.6 + 1.5 * ((k - 4) / 14) ** .6; d = 3.5 - x
    put(pad([55 * (1 + .058 * (k % 7)) * (2 if k % 3 == 0 else 1)], d, .25, .03, 380), AT[16] + x, .2, rng.uniform(-.8, .8), .3)
put(boom(1.6, 190, 30, 3.4), AT[17], 1.1, 0, .5); put(crack(1.0), AT[17], .6); put(whoosh(.45, 60, 2600, .7), AT[17] + .32, 1.2); put(boom(1.2, 170, 34, 3), AT[17] + .75, 1.15, .1, .4); put(taiko(54, .7, 2.6), AT[17] + .75, .9, .1); put(whoosh(.45, 200, 5000, .8), AT[17] + 1.0, .7, .3); put(boom(1.4, 120, 38), AT[17] + 1.42, .95); put(crack(1), AT[17] + 1.42, .9, .5); put(band(noise(.9), 40, 260) * 1.6, AT[17] + 2.1, .7, -.2)
put(boom(1.6, 100, 36), AT[18], .95); put(fade(band(noise(3.0), 50, 380) * 1.3, .1, .2), AT[18] + .1, .5); put(crack(.6), AT[18] + .7, .8); put(sweep(900, 300, .62, .10, 1), AT[18] + 1.2, .5, .1); put(glass(1174, .8, .5), AT[18] + 1.83, .3, 0, .5); put(taiko(160, .15, 1.4), AT[18] + 1.82, .4)
put(whoosh(.55, 80, 1200, .5), AT[18] + 2.78, .9, -.3); put(boom(1.2, 110, 40), AT[18] + 3.26, .85, -.3)
put(whoosh(.9, 500, 6000, .3), AT[19], .8, .3); put(glass(D["D6"], 1.8), AT[19] + .1, .4, .3, .6)
put(pad([D["D2"], D["A2"], D["D3"], D["F3"]], 5.1, .8, .05, 800), AT[19], .6); his(AT[19] + .5, .45); his(AT[19] + 2.7, .55); hers(AT[19] + .8, .15, .31); hers(AT[19] + 2.9, .19, .31)
for k in range(11): put(taiko(62, .8, 1 + k * .12), AT[19] + 2.6 + k * .222, .16 + k * .06)

# clip 5: together
drums(AT[20], AT[20] + 1.15, 164, .6); put(boom(1.0, 130, 42), AT[20] + .12, .9); put(crack(.8), AT[20] + .14, 1.0); put(whoosh(.3, 900, 8000), AT[20] + .85, .8, .3); bloom(AT[20] + 1.45, 587, .7)
for k in range(6): put(glass(587 * 2 ** (k / 6), .7), AT[20] + 1.5 + k * .1, .3, -.5 + .2 * k, .5)
drums(AT[21], AT[22], 164, .55); put(pad([D["D2"], D["A2"], D["F3"]], 3.5, .05, .1, 700), AT[21], .5); his(AT[21] + .05, .5, .22); hers(AT[21] + 1.4, .2, .09)
put(taiko(240, .2, 2.4), AT[21] + .08, .8); put(whoosh(.9, 120, 3000, .6), AT[21] + .34, 1.1)
for k in range(3): put(crack(.45), AT[21] + (.62, .80, .96)[k], .9, -.4 + .4 * k); put(taiko(90 - 10 * k, .4, 2), AT[21] + (.62, .80, .96)[k], .6, -.4 + .4 * k); put(whoosh(.2, 900, 8000), AT[21] + (1.88, 2.20, 2.55)[k] - .16, .4, -.4 + .4 * k); bloom(AT[21] + (1.88, 2.20, 2.55)[k] + .08, 587 * (1, 1.19, 1.5)[k], .75)
put(pad([36.7, 38.9, 73.4], 2.6, .3, .3, 260), AT[22], 1.5); put(boom(2.6, 60, 27, 1.6), AT[22] + .05, 1.1, 0, .6); put(whoosh(2.4, 40, 600, .9), AT[22] + .1, 1.1)
for x, g, p in ((1.18, .75, -.6), (1.42, .6, .5), (1.62, .9, -.1), (1.9, .7, .7), (2.12, 1.0, .2)): put(crack(.5), AT[22] + x, g, p, .4); put(slump(.5), AT[22] + x + .06, g * .6, p, .3)   # chimneys and the clock tower break against the lid
put(fade(band(noise(2.0), 90, 1100) * 1.5, .01, .06), AT[23], .55, 0, .1); put(whoosh(.35, 400, 4000, .3), AT[23] + .08, .7)       # the flame goes out, the wind goes on
put(pad([D["D3"], D["F3"]], 1.0, .4, .2, 500), AT[23] + 1.2, .4)
put(whoosh(.5, 200, 1800, .4), AT[24] + .1, .6); put(clank(), AT[24] + .22, .7); put(glass(D["D5"], 1.0), AT[24] + .5, .3, -.2, .6)
put(whoosh(.45, 300, 2400, .4), AT[24] + 1.1, .55); put(glass(D["Fs5"], 1.0), AT[24] + 1.3, .32, .2, .6)
for k in range(90):
    x = 1.75 + 2.1 * (k / 90) ** .62; put(glass(D[("D5", "Fs5", "A5", "D6", "E6", "A6")[k % 6]], .8, .5), AT[24] + x, .08 + .0012 * k, rng.uniform(-.9, .9), .7)
    if k % 5 == 0: put(clank(), AT[24] + x, .16, rng.uniform(-.9, .9), .4)
put(pad([D["D3"], D["A3"], D["D4"], D["Fs4"], D["A4"]], 2.7, 1.5, .1, 1700, .3), AT[24] + 1.4, .85); put(whoosh(2.3, 200, 5000, .95), AT[24] + 1.7, .7)

# clip 6: up, nothing, everything
for k in range(17): put(glass(D["D5"] * 2 ** (k / 8), .6), AT[25] + .3 + k * .1, .26, (k % 2) * 1.2 - .6, .4)
drums(AT[25], AT[26], 176, .5); put(whoosh(2.0, 120, 6000, .95), AT[25], .9)
put(sweep(146.8, 1174.7, 1.5, .30, 1.4), AT[26], .8, 0, .5); put(sweep(220, 1760, 1.5, .22, 1.4), AT[26], .8, .2, .5); put(pad([D["D3"], D["A3"], D["D4"]], 1.5, .5, .01, 1500, .3), AT[26], .8); put(taiko(48, 1.0, 1), AT[26] + .45, .5); put(taiko(48, .8, 1.4), AT[26] + 1.0, .7)
put(boom(1.1, 210, 26, 4), AT[27], 1.8, 0, .1); put(crack(.9), AT[27] + .01, 1.4, 0, .05); put(taiko(44, 1.0, 3), AT[27], 1.4, 0, .05)          # the loudest thing in the film, then nothing
put(whoosh(1.15, 300, 7000, .95), AT[27] + 1.4, 1.0); put(pad([D["D3"], D["A3"], D["D4"], D["Fs4"]], 1.2, .9, .02, 1800, .3), AT[27] + 1.4, .8)
for k in range(26): put(glass(D[("D5", "Fs5", "A5", "D6")[k % 4]] * (1 + k // 13), .5), AT[27] + 1.42 + k * .042, .12 + k * .006, rng.uniform(-.8, .8), .5)
put(boom(2.2, 90, 40, 1.2), AT[28], .8); put(slump(1.2), AT[28] + .1, .5, -.4); put(slump(1.2), AT[28] + .25, .5, .4)
for at, ch in ((AT[28], ("D3", "A3", "D4", "Fs4", "A4")), (AT[28] + 1.75, ("G3", "D4", "G4", "B4")), (AT[29], ("A3", "E4", "A4", "D5")), (AT[29] + 1.75, ("D3", "D4", "Fs4", "A4", "D5"))): put(pad([D[c] for c in ch], 2.3, .2, .6, 2200, .25), at, .62, 0, .4)
for k, n in enumerate(("D4", "Fs4", "G4", "D4", "A4", "G4", "Fs4", "D4", "G4", "A4", "Fs4", "D4")): put(pluck(D[n], 1.4), AT[28] + .2 + k * .3, .5, -.25)
for k, n in enumerate(("A5", "D6", "Fs6", "E6", "D6", "A5")): put(glass(D[n], 1.4), AT[28] + .35 + k * .3, .13, .35, .6)
for k in range(9): bird(AT[28] + 1.2 + k * .5)
for k in range(4): put(clank(), AT[28] + 1.7 + k * .37, .10, rng.uniform(-.8, .8), .5); put(slump(.3), AT[28] + 1.72 + k * .37, .22, rng.uniform(-.8, .8), .3)
for k in range(5): put(whoosh(.45, 150, 1100, .5), AT[29] + .9 + k * .42, .42, -.3); put(slump(.25), AT[29] + 1.1 + k * .42, .35, -.35)       # oars, in a hurry
put(pluck(D["A2"], 1.0), AT[29] + 2.95, .6)
put(whoosh(2.0, 60, 1500, 1.35), AT[30], 1.25)
for k, f in enumerate((D["D4"], D["Fs4"], D["A4"], D["D5"])): put(taiko(150 + 30 * k, .15, 1.6), AT[30] + k * .5, .6); put(pluck(f, .5), AT[30] + k * .5, .5)

# ---- reverb, duck to true silence where the film needs it, limit, write ----
ir_t = tt(2.6); ir = np.stack([rng.standard_normal(len(ir_t)) * np.exp(-ir_t * 2.6) for _ in (0, 1)], 1).astype(np.float32); ir *= 0.055
L = 1 << int(np.ceil(np.log2(N + len(ir))))
for c in (0, 1): mix[:, c] += np.fft.irfft(np.fft.rfft(wet[:, c], L) * np.fft.rfft(ir[:, c], L), L)[:N].astype(np.float32)
g = np.ones(N, np.float32)
def hush(a, b, to=0.0, ramp=.03):
    i, j, r = int(a * SR), int(b * SR), int(ramp * SR)
    g[i:j] = np.minimum(g[i:j], to); g[i - r:i] = np.minimum(g[i - r:i], np.linspace(1, to, r)); g[j:j + r] = np.minimum(g[j:j + r], np.linspace(to, 1, r))
hush(AT[3] + .30, AT[4] + .20); hush(AT[15] + 3.0, AT[16] + .10, .10, .05); hush(AT[17] - .06, AT[17] - .004, 0, .02); hush(AT[20] + 1.2, AT[20] + 1.44, .05, .02); hush(AT[27] + .55, AT[27] + 1.38)
mix *= g[:, None]
ref = np.percentile(np.abs(mix), 99.6)
mix = np.tanh(mix / ref) * .80                                        # everything else stays below the finishing blow
i, j = int(AT[27] * SR), int((AT[27] + .6) * SR); mix[i:j] = np.tanh(mix[i:j] / .80 * 1.6) * .93
os.makedirs(os.path.join(HERE, "..", "animatic"), exist_ok=True)
out = os.path.join(HERE, "..", "animatic", "temp_track.wav")
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
print("wrote", out, round(N / SR, 2), "s, peak", float(np.abs(mix).max()).__round__(3))
