"""Builds ../site/ (the production page) from ../production.json, ../frames, ../sheets and ../animatic.  Run: python3 page.py"""
import base64, html, json, os, shutil
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(H, ".."); SITE = os.path.join(ROOT, "site")
P = json.load(open(os.path.join(ROOT, "production.json"))); S = P["shots"]; e = html.escape
FONT = base64.b64encode(open("/tmp/claude-0/s/668690163765/scratchpad/font/Black.woff2", "rb").read()).decode() if os.path.exists("/tmp/claude-0/s/668690163765/scratchpad/font/Black.woff2") else open(os.path.join(H, "font.b64")).read()
open(os.path.join(H, "font.b64"), "w").write(FONT)
for d in ("frames", "small", "sheets"): os.makedirs(os.path.join(SITE, d), exist_ok=True)

def pic(src, dst, w, q):
    if not os.path.exists(src): return False
    if os.path.exists(dst) and os.path.getmtime(dst) > os.path.getmtime(src): return True
    im = Image.open(src).convert("RGB"); im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS) if im.width > w else im
    im.save(dst, quality=q, optimize=True, progressive=True) if dst.endswith("jpg") else im.save(dst, quality=q, method=6); return True

for s in S:
    n = f"{s['n']:02d}"; src = os.path.join(ROOT, "frames", n + ".jpg")
    pic(src, os.path.join(SITE, "frames", n + ".jpg"), 1080, 88); pic(src, os.path.join(SITE, "small", n + ".webp"), 420, 80)
for s in P["sheets"]:
    src = os.path.join(ROOT, "sheets", s["id"] + ".jpg"); pic(src, os.path.join(SITE, "sheets", s["id"] + ".jpg"), 1800, 90); pic(src, os.path.join(SITE, "small", s["id"] + ".webp"), 900, 82)
mp4 = os.path.join(ROOT, "out", "page.mp4")
if os.path.exists(mp4): shutil.copy(mp4, os.path.join(SITE, "rough-cut.mp4"))

def clock(t): return f"{int(t // 60)}:{t % 60:04.1f}".replace(".0", "")
def names(c): return ", then ".join([", ".join(P_NAMES[r] for r in c["sheets"]), f"frames {min(x['n'] for x in S if x['clip'] == c['id'])} to {max(x['n'] for x in S if x['clip'] == c['id'])}"])
P_NAMES = {s["id"]: s["name"] for s in P["sheets"]}
def line(w, t): return f'<q class="{"his" if w == "Wherry" else "hers" if w == "Tamsin" else "else"}">{e(t)}</q>'

frames = lambda c: "".join(f'''<li><button class="fr" id="shot-{s['n']}" data-n="{s['n']}"><img src="small/{s['n']:02d}.webp" width="420" height="747" loading="lazy" alt="Shot {s['n']}: {e(s['beats'][0][1])}"><b>{s['n']}. {e(s['name'])}</b><span>{clock(s['start'])}, {s['d']:g} s</span></button></li>''' for s in S if s["clip"] == c["id"])
clips = "".join(f'''<section class="band clip c{c['id']}" id="clip-{c['id']}"><div class="in"><header><h2>Clip {c['id']}: {e(c['name'])}</h2><p>{e(c['purpose'])}.</p></header>
<p class="tap">Tap a frame for its picture prompt and its single-shot prompt.</p><ol class="strip" tabindex="0" aria-label="Frames of clip {c['id']}">{frames(c)}</ol>
<div class="two"><div><h3>Attach these pictures, in this order</h3><ol class="att">{"".join(f'<li>{e(x)}</li>' for x in c['pictures'])}</ol><p class="set">Set 9:16, 15 seconds, 480p for a test. Genre {c['genre']}, tempo {c['tempo']}.</p></div>
<div class="pr"><div class="bar"><h3>Clip prompt</h3><button class="cp" data-c="{c['id']}">Copy prompt</button></div><pre id="cp-{c['id']}">{e(c['prompt'])}</pre></div></div></div></section>''' for c in P["clips"])
cast = "".join(f'''<figure class="{'wide' if s['id'] in ('wherry', 'tamsin') else ''}"><button class="sh" data-s="{s['id']}"><img src="small/{s['id']}.webp" width="900" height="600" loading="lazy" alt="Reference sheet: {e(s['name'])}"></button><figcaption><b>{e(s['name'])}</b> {e(s['role'])}. {e(s['why'])}</figcaption></figure>''' for s in P["sheets"])
moves = "".join(f'<tr><td>{e(m["name"])}</td><td>{e(m["who"])}</td><td>{e(m["what"])}</td></tr>' for m in P["moves"])
edits = "".join(f'<li><b>Shot {s["n"]}, {e(s["name"])}.</b> {e(s["edit"])}</li>' for s in S if s.get("edit"))
data = json.dumps(dict(shots=[dict(n=s["n"], name=s["name"], time=f"{clock(s['start'])} to {clock(s['end'])}", d=s["d"], gen=s["gen"], clip=s["clip"], look=s["look"], beats=s["beats"], line=s["line"], say=s["say"], camera=s["camera"], sound=s["sound"], move=s["move"], who=s["move_who"], refs=[P_NAMES[r] for r in s["refs"]], rest=s["rest"], img=s["image_prompt"], vid=s["shot_prompt"]) for s in S],
    sheets=[dict(id=s["id"], name=s["name"]) for s in P["sheets"]]), ensure_ascii=False).replace("<", "\\u003c")
T = open(os.path.join(H, "page.html")).read()
SCRIPT = e(open(os.path.join(SITE, "wrong-island-script.txt")).read())
ZIP = str(round((sum(os.path.getsize(os.path.join(SITE, d, f)) for d in ("frames", "sheets") for f in os.listdir(os.path.join(SITE, d))) + os.path.getsize(os.path.join(SITE, "rough-cut.mp4"))) / 1e6 + .2))
for k, v in dict(ZIP=ZIP, FONT=FONT, SCRIPT=SCRIPT, CLIPS=clips, CAST=cast, MOVES=moves, EDITS=edits, DATA=data, LOGLINE=e(P["logline"]), STORY="".join(f"<p>{e(x)}</p>" for x in P["story"])).items(): T = T.replace("{{" + k + "}}", v)
assert "{{" not in T, T[T.index("{{"):][:60]
open(os.path.join(SITE, "index.html"), "w").write(T)
tot = sum(os.path.getsize(os.path.join(a, f)) for a, _, fs in os.walk(SITE) for f in fs)
print("index", len(T) // 1024, "KB, site", round(tot / 1e6, 1), "MB,", sum(len(fs) for _, _, fs in os.walk(SITE)), "files")
