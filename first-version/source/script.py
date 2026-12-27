"""Writes the film as a Fountain screenplay (plain text), ready for Anime Studio's script upload. ../site/wrong-island-script.txt"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); P = json.load(open(os.path.join(H, "..", "production.json")))
NAME = {s["id"]: s["name"] for s in P["sheets"]}; ex = lambda t: f"{int(t // 60)}:{t % 60:04.1f}".replace(".0", "")
o = ["Title: WRONG ISLAND", "Credit: Episode 1: The city of lamps", "Notes: 90 seconds. Vertical 9:16. 30 shots in 6 clips of 15 seconds.", "", "# THE FILM", "", P["logline"], "", "# HOW IT LOOKS", "",
 "Hand-drawn 2D anime. Two worlds share the picture. Wherry's world is flat orange, red, cream and black print with thick outlines. Tamsin's world is midnight blue engraving with fine white lines and small gold lamps. When they fight, the picture is torn between the two.", "", "# WHO IS IN IT", ""]
for s in P["sheets"]:
    if s["id"] == "weapons": continue
    o += [f"{s['name'].upper()}. {s['look']}", ""]
for c in P["clips"]:
    o += [f"# CLIP {c['id']}: {c['name'].upper()}", "", f"= {c['state']}", ""]
    for s in [x for x in P["shots"] if x["clip"] == c["id"]]:
        o += [f".SHOT {s['n']}. {s['name'].upper()} ({ex(s['start'])}, {s['d']:g} SECONDS) #{s['n']}#", "", f"{s['look'][0].upper() + s['look'][1:]}. {s['camera']}.", ""]
        L = [(t, 0, b) for t, b in s["beats"]] + [(t, 1, (w, l, y)) for t, (w, l), y in zip(s["line_at"], s["line"], s["say"])]
        for t, k, x in sorted(L, key=lambda q: (q[0], q[1])): o += [x, ""] if not k else [x[0].upper(), f"({x[2]})", x[1], ""]
        if s["move"]: o += [f"SUPER: {s['move'].upper()}", ""]
        if s["card"]: o += [f"SUPER: {s['card']}", ""]
        o += [f"SOUND: {s['sound']}.", ""]
o += ["> THE END <"]
t = "\n".join(o); os.makedirs(os.path.join(H, "..", "site"), exist_ok=True); open(os.path.join(H, "..", "site", "wrong-island-script.txt"), "w").write(t); print(len(t.split()), "words,", len(t), "characters")
