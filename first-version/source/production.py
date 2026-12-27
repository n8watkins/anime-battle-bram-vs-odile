"""Single source of truth for WRONG ISLAND, episode 1 (script, timing, image prompts, video prompts).
Run: python3 -I production.py  -> writes ../production.json
"""
import json, os

# ---------- people, always described with the same words ----------
WHERRY = ("Wherry, a broad, sun-browned ferryman of about thirty with heavy sleepy eyelids, a short dark beard, black hair in a rough knot "
          "held by a wooden peg, a bulky marigold life-vest made of stitched cork blocks over a cream shirt, brick-red trousers rolled to the "
          "shin, cream rope wound round his waist and forearms, a brass ferry token on a cord round his neck, bare feet, and one dark wooden rowing oar, taller than he is, with a wide flat "
          "blade and a cream-painted tip")
WHERRY_HURT = WHERRY.replace("stitched cork blocks over", "stitched cork blocks (two blocks are missing from the right front) over")
WHERRY_FACE = ("Wherry, a broad, sun-browned man of about thirty with heavy sleepy eyelids, a short dark beard, black hair in a rough knot held "
               "by a wooden peg, and a bulky marigold life-vest made of stitched cork blocks")
SLEEPY, AWAKE = "heavy sleepy eyelids", "wide-open, sharp brown eyes"   # he wakes up at the end of shot 10 and is sleepy again only in 29 and 30
WHERRY_AWAKE, WHERRY_HURT_AWAKE, WHERRY_FACE_AWAKE = (w.replace(SLEEPY, AWAKE) for w in (WHERRY, WHERRY_HURT, WHERRY_FACE))
MAP = "Its cover shows a black sailing boat with red sails and the words PORT SUNDAY."
def TAMSIN(bulbs="glowing softly", cage="holding a blue-white flame", hook="a short white-hot steel hook"):
    return ("Tamsin, a tall, narrow woman in her late forties with a pale angular face, ash-brown hair going grey in one thick plait coiled "
            "round her crown, an old burn scar on the left side of her jaw, a long, belted lamplighter's coat of candle-white waxed canvas, closed to the knee, whose hem "
            "is cut into long strips burnt black at the tips, rolled sleeves, forearms black with lamp soot, a chest strap of small glass bulbs "
            f"({bulbs}), and one black steel lamplighter's pole, taller than she is, topped by a small iron cage {cage}, with {hook} just below it")
TAMSIN_FACE = ("Tamsin, a woman in her late forties with a pale angular face, ash-brown hair going grey in one thick plait coiled round her "
               "crown, an old burn scar on the left side of her jaw and the high collar of a candle-white waxed canvas coat")
DEAD = "all broken and dark"
SLATE = ("six storeys tall and made of solid darkness: broken black slate plates, sloped mountain shoulders, very long heavy arms, a few dead "
         "street lamps it has swallowed stuck between the plates, and for a face a perfectly black round disc edged by a thin pale-gold ring of "
         "light, like a total eclipse")
UNLIT = "one of the Unlit, a giant " + SLATE
GIANTS = "the Unlit, each one a giant " + SLATE
PIP = ("Pip, a skinny, freckled young apprentice with ginger hair, round wire spectacles, a dull, dented brass fire helmet far too large, a cream "
       "shirt, a dark blue apron and a fat brown sketchbook")
BO = ("Auntie Bo, a tiny, round, permanently unimpressed old lady in a plum travelling coat and a flowered headscarf, sitting on an enormous "
      "wedding gift box tied with cream ribbon")
SKY = ("the biggest of the Unlit, as wide as the whole city: a face like a vast, flat, perfectly black round lid edged by one thin pale-gold ring, and "
       "round it a body of broken black slate in which whole streets it has swallowed are stuck, roofs, bridges and dead street lamps hanging out of it at "
       "every angle")
VIGIL = ("Vigil, a steep stone city stacked up a sea rock under a moonless, almost black night sky, with thousands of blue-white street lamps on "
         "black iron posts, narrow stairs, arched bridges, slate roofs and one tall square clock tower")
VIGIL_BELOW = VIGIL.replace("arched bridges, slate roofs and one tall square clock tower", "arched bridges and slate roofs")
VIGIL_DARK = ("Vigil, a steep stone city stacked up a sea rock, every single street lamp dead, only the edges of its slate roofs, stairs and "
              "square clock tower showing")

STYLES = {
    "NIGHT": ("hand-drawn 2D anime film frame in a copperplate-engraving look: thin precise ink lines, dense cross-hatching in the shadows, "
              "indigo, slate and silver, cold blue-white lamplight, strong silhouettes."),
    "PRINT": ("hand-drawn 2D anime film frame in a bold linocut-print look: thick black brush contours, flat inks in marigold, vermilion and "
              "cream, slightly misregistered colour, paper grain, any sun rays in two shades of marigold, huge simple shapes, the picture "
              "running off every edge."),
    "SPLIT": ("hand-drawn 2D anime film frame, one continuous scene in two looks that meet along {slot}. Wherry's side, on the left: linocut "
              "print, thick black brush contours, flat marigold, vermilion and cream, paper grain. Tamsin's side, on the right: copperplate "
              "engraving, thin ink lines, cross-hatching, indigo and silver, blue-white light."),
    "BLACKOUT": ("hand-drawn 2D anime film frame, almost completely black. The only light is {slot}. Edges are picked out in thin engraved "
                 "lines and everything else is lost in darkness."),
    "INVERT": ("anime impact frame in inverted colour: stark black and white, vermilion in one place only, the crack. Raw brush texture, "
               "hand-cut speed lines of uneven length."),
    "DAWN": ("hand-drawn 2D anime film frame in a new look that joins both: fine engraved ink lines over rich flat colour in marigold, rose, "
             "turquoise and cream, golden sunrise light, painted clouds."),
    "PAPER": ("everything built from layered cut paper: coloured card with visible cut edges, soft shadows between the layers, candy-bright "
              "pink, mint and lemon, handmade and playful."),
}
LOOKS = {"NIGHT": "blue engraving", "PRINT": "orange linocut print", "SPLIT": "left half orange print, right half blue engraving",
         "BLACKOUT": "almost black, thin engraved edges", "INVERT": "black and white, only the crack is red",
         "DAWN": "full sunrise colour with fine ink lines", "PAPER": "layered cut paper"}
IMG_HEAD = ("Redraw the attached storyboard frame as a finished film still. Keep its layout, poses, camera angle and left-right positions. Take "
            "faces, clothes and weapons from the attached character sheets.")
IMG_TAIL = "Vertical 9:16, one single picture, no panel borders, no captions, no watermark."

CLIPS = [
    dict(id=1, name="Wrong island", start=0, tempo="Auto", genre="Fight",
         purpose="The danger, the rule, the joke and the title, all in the first ten seconds",
         state="Night. The only street lamp that still works is flickering."),
    dict(id=2, name="What are you?", start=15, tempo="Auto", genre="Fight",
         purpose="A misunderstanding, two art styles colliding, and the one thing that wakes him up",
         state="Wherry still has his map and his whole vest. The city is lit, except for one dark street."),
    dict(id=3, name="The duel", start=30, tempo="Rapid", genre="Fight",
         purpose="Two complete fighting styles. Every exchange costs the city light, and neither of them notices",
         state="His map is gone. His eyes are now wide open and sharp and stay that way."),
    dict(id=4, name="Lights out", start=45, tempo="Auto", genre="Thriller",
         purpose="The horror drop, the giants, and the truce",
         state="Every lamp in the city is out. His eyes are wide open and sharp. Two cork blocks are missing from the right front of his vest. The bulbs on her chest strap are "
               "broken and dark."),
    dict(id=5, name="Not enough light", start=60, tempo="Fast", genre="Fight",
         purpose="The team-up pays off, then something too big for two people, then the whole city helps",
         state="His eyes are wide open and sharp. Two cork blocks are missing from his vest. Her chest bulbs are broken. The flame on her pole is blazing."),
    dict(id=6, name="Good morning", start=75, tempo="Fast", genre="Fight",
         purpose="The finisher, the first sunrise in a hundred years, the reason he is always lost, and the loop",
         state="His eyes are wide open and sharp until the sunrise, and sleepy again in the last two shots. Two cork blocks are missing from his vest. Her chest "
               "bulbs are broken. After the sunrise the cage on her pole is empty."),
]

S = []
def shot(n, clip, d, name, style, refs, beats, camera, sound, img, motion, line=(), move=None, card=None, slot=None, at=0, edit=None, looks=None):
    S.append(dict(n=n, clip=clip, d=d, name=name, style=style, refs=refs, beats=[list(b) for b in beats], camera=camera, sound=sound, img=img,
                  motion=motion, line=[[l[0], l[1]] for l in line], line_at=[l[2] for l in line], say=[l[3] for l in line],
                  move=move[1] if move else None, move_who=move[0] if move else None, move_at=move[2] if move else None, card=card, slot=slot,
                  picture_at=at, edit=edit, look=looks or LOOKS[style]))

# ================= CLIP 1 : 0:00 - 0:15 =================
shot(1, 1, 3.0, "Stay in the light", "NIGHT", ["wherry", "unlit", "vigil"],
     [(0, "The street lamp is out. A giant leans over the street and its house-sized fist is falling on a man reading a map."),
      (.5, "The lamp flickers on. No giant. An empty street. He tilts the map to the light."),
      (1.1, "Out again. The giant is back and the fist is twice as close."),
      (1.6, "On. Nothing there."),
      (2.2, "The lamp bursts for good. The fist keeps coming.")],
     "Low, a few steps in front of him, slow push in",
     "The whoosh of the fist at full volume, cut dead to lamp buzz and paper rustle whenever the light is on",
     f"Low angle up a narrow, steep stone street at night. In the middle of the frame, a quarter of the frame tall, stands {WHERRY}. He holds a "
     f"big paper map open in front of his chest and reads it calmly, completely unaware, the oar slung across his back. {MAP} Beside him a dead iron "
     f"street lamp carries a small enamel sign that reads STAY IN THE LIGHT. Behind the houses, black against a bank of pale silver fog, leans "
     f"{UNLIT}. It looks straight down at him, and one house-sized fist, its four knuckles edged in pale gold, is already dropping straight onto "
     f"him from the top of the frame.",
     "The street lamp flickers. Each time it goes dark, a giant of black slate stands over the street and its fist is falling. Each time it "
     "comes back on, the street is empty. At the end the lamp bursts and the fist keeps coming. The man never looks up from his map.",
     at=1.35, edit="Safest route: make two takes from the same camera position, one with the giant and one with the empty lit street, and cut "
                   "between them on the flicker.")
shot(2, 1, 2.0, "Upside down", "NIGHT", ["wherry", "unlit"],
     [(0, "He frowns at the map. Its cover, facing us, shows a sailing boat and the words PORT SUNDAY."),
      (1.15, "He turns it upside down. Now it makes sense."),
      (1.5, "He nods. Behind his head, four gold-edged knuckles fill the sky.")],
     "Dead centre, medium close-up, locked", "A muffled hush, one crackle of paper",
     f"Medium close-up, straight on, symmetrical, deadpan. {WHERRY_FACE} holds a big crumpled paper map in front of his chest. We see its cover, "
     f"upside down: a simple black sailing boat with red sails and the words PORT SUNDAY. One eyebrow is raised and he is nodding, satisfied. "
     f"Pale-gold light falls on him from above. Right behind his head, sharp enough to count, the four gold-edged slate knuckles of a colossal "
     f"fist fill the whole sky. He has not noticed.",
     "He frowns at his map, turns it upside down in one quick snap and nods, satisfied. Behind his head four giant knuckles grow until they fill "
     "the sky. He does not notice.",
     line=[("Wherry", "Huh.", .7, "a small puzzled hum")], at=1.6,
     edit="If the lettering melts while the map turns, cut between two stills on the snap.")
shot(3, 1, 2.0, "No look", "PRINT", ["wherry", "unlit", "weapons"],
     [(0, "Eyes still on the map, he puts the oar up with one hand. The flat of the blade meets the fist and the fist stops dead."),
      (.12, "The whole frame flips to orange print. Nothing moves."),
      (1.3, "One thin crack starts at the giant's knuckles.")],
     "Flat, straight-on wide, dead still", "One wooden clack, like a door knocker, then total silence",
     f"Flat, straight-on wide view, full figure, he faces us, total stillness. On the left {WHERRY}. He is still looking down at the paper map in the hand on the left side of the picture. {MAP} His other arm, on the right side of the picture next to the fist, holds the oar straight up, one-handed and lazy, and the flat of its blade has stopped a house-sized black slate fist dead. The giant's arm "
     f"runs out of the top right corner. Fist and arm are one solid black shape against a flat marigold sky, with one jagged cream crack just "
     f"starting at the knuckles.",
     "A house-sized fist drops and stops dead against the flat of his oar. Then the picture is almost still. Only the rope end at his waist and a few crumbs "
     "of slate move. A thin jagged crack starts at the giant's "
     "knuckles and creeps up its arm. The man keeps reading.", at=1.5)
shot(4, 1, 4.0, "The late hit", "PRINT", ["wherry", "unlit"],
     [(0, "He walks toward us, folding the map. The giant stands frozen behind him."),
      (2.1, "The wake of his swing finally arrives. It tears up the street and blows the giant upward into tumbling slate."),
      (2.35, "Title: WRONG ISLAND."),
      (3.2, "Behind his back the pieces slide together again. He has not noticed.")],
     "Low, moving backward in front of him", "Bare footsteps that never stop, then the biggest hit so far",
     f"{WHERRY} walks straight toward us down the middle of a narrow street, calmly folding a paper map, eyes half closed, the oar over his "
     f"shoulder. The map is folded small, so only the black sailing boat with red sails shows, no words. Behind him a colossal black slate giant with a round black disc for a face has just been blown upward into tumbling slabs, and a "
     f"huge V-shaped wave of marigold and vermilion paving stones rips up the street behind him like the wake of a boat. The slabs leave one "
     f"wide empty wedge of flat marigold sky between them, from the middle of the frame to the top edge.",
     "He walks toward the camera, folding his map, and never looks back. Behind him the giant stands frozen. Then a wave tears up the street from "
     "behind, throws paving stones aside and blows the giant upward into tumbling slabs. In the last second the slabs begin to slide back "
     "together behind his back.", move=("Wherry", "Wake", 1.55), card="WRONG ISLAND", at=2.75)
shot(5, 1, 4.0, "The city of lamps", "NIGHT", ["bo", "vigil"],
     [(0, "Auntie Bo, arms folded, on a wedding present in a small orange ferry."),
      (1.9, "The camera shoots straight up through thousands of cold lamps."),
      (3.3, "It lands on two small figures beside a lamp on the highest roof. They are already looking down.")],
     "Close on Auntie Bo, then one fast rise to the top of the city", "Water against wood, then wind and a thousand lamps buzzing past",
     f"Epic vertical view from the water. {VIGIL_BELOW}, towers up behind the whole frame above a black sea and runs off the top edge. Halfway up, one single street is completely "
     f"dark and a column of dust still rises from it. In the near foreground, large in the middle of the frame, a flat-bottomed wooden ferryboat "
     f"painted faded marigold is tied to a stone pier, and in it sits {BO}, arms folded, staring flatly at us. The boat and her red flowered headscarf are the only warm colours in the picture.",
     "The old lady sits with folded arms and says her line without moving her face. Then the camera rises fast, straight up the face of the city, "
     "past thousands of blue-white lamps, and stops on two small figures on the highest roof who are looking down.",
     line=[("Auntie Bo", "This is not my stop.", .15, "flat, unimpressed")], at=.9)

# ================= CLIP 2 : 0:15 - 0:30 =================
shot(6, 2, 4.0, "Only giants can", "NIGHT", ["tamsin", "pip", "wherry"],
     [(0, "From above: a small orange figure strolls down a street where every lamp is dead."),
      (1.75, "Beside a lamp on the highest roof. Pip is thrilled. Tamsin is not."),
      (3.4, "She steps sideways into the lamp. It flares white, goes out, and she is gone.")],
     "Straight down into the street, then a low angle on the two of them", "Coat strips snapping in the wind, then one glass chime and darkness",
     f"Low angle on a slate rooftop beside a lit iron street lamp, at night. On the right stands {TAMSIN()}. She is tall and still and looks down "
     f"to the left with narrowed eyes, her coat strips streaming in the wind. On the left {PIP}, leans over the edge of the roof and points down, "
     f"delighted. The lamp between them is the only light and puts a blue-white edge on both.",
     "The apprentice points down, delighted. The captain does not move, only her coat strips blow. Then she steps sideways into the lamp beside "
     "her: it flares white, goes dark, and she is gone. The apprentice stands alone in the dark.",
     line=[("Pip", "He's walking through the dark!", .1, "thrilled, whispering loudly"), ("Tamsin", "Only giants can.", 2.1, "cold, low")], at=2.6)
shot(7, 2, 3.0, "Asking a statue", "NIGHT", ["wherry", "tamsin", "weapons"],
     [(0, "Wherry politely asks a stone statue for directions. A borrowed street-lamp head is roped to the oar on his back."),
      (1.6, "Behind his ear the dark lamp glass turns white."),
      (2.2, "A soot-black hand presses against it from the inside.")],
     "Two-shot of man and statue, slow creep toward the lamp glass", "Polite small talk, then one rising glass note",
     f"Small moonless city square at night. On the far left stands a weathered stone statue of a robed scholar. Next to it {WHERRY} stands upright, turns his head politely toward the statue and holds out his paper map to it with both hands. {MAP} The head of an iron street lamp is roped to the blade of the oar on his back, so it hangs right "
     f"behind his ear on the right side of the frame. Its glass glows blinding white and a soot-black hand is pressed against it from the inside. "
     f"Comedy in front, menace behind.",
     "The stone statue is at the far left edge. He is in the middle, facing left toward it, the lamp head on his back on the right. He holds the map out to the statue and waits politely for an answer. Behind his ear the lamp glass slowly turns white, and a black hand "
     "presses against it from the inside. He does not notice.",
     line=[("Wherry", "Excuse me. Is this Port Sunday?", .15, "polite, friendly")], at=2.45)
shot(8, 2, 2.0, "First contact", "SPLIT", ["wherry", "tamsin", "weapons"],
     [(0, "The glass bursts. Tamsin comes out of the lamp to the waist, hook first."),
      (.3, "The flat of the oar is in the way. He is still facing the statue. Only his eyes have moved."),
      (.35, "The picture tears in two: his half is print, her half is engraving.")],
     "Locked, one hard shake on contact", "Glass burst, hot steel on wood, a ring that keeps ringing",
     f"The first strike of the duel, frozen at the instant of contact. On the right {TAMSIN()}, bursts to the waist out of the broken glass of a "
     f"street lamp, pole thrust forward, the white-hot hook stopped a hand's width from Wherry's neck. On the left {WHERRY}. At the far left edge stands the stone statue he was talking to, now a flat black shape, and he still holds his paper map in front of his chest. The flat of his oar is in the way and he has only moved his eyes. A ring-shaped shockwave bursts out from the point where hook and oar meet, broken glass hanging "
     f"in the air.",
     "The instant of contact. Glass shards fly outward, a ring of force spreads, her coat strips whip forward. He only moves his eyes. The left "
     "half stays orange print and the right half stays blue engraving.",
     move=("Tamsin", "Wick-step", .55), slot="a jagged, crackling tear that runs through the point where the two weapons meet", at=.6,
     edit="Freeze three frames on the contact, then let it run.")
shot(9, 2, 3.0, "Lost", "SPLIT", ["wherry", "tamsin", "weapons"],
     [(0, "She strains with both hands. He holds her off with one."),
      (1.4, "Half a second of steam and creaking wood."),
      (1.9, "He thinks about it, and shows her the map.")],
     "Tight two-shot, very slow push in", "Hot steel hissing on wet wood, stone cracking under bare feet",
     f"Tight two-shot, faces close together over crossed weapons. On the right {TAMSIN_FACE}. She clenches her teeth and pushes with both "
     f"soot-black hands. On the left {WHERRY_FACE}. He holds her off with one hand on his oar and no effort at all, and with the other hand shows "
     f"her his paper map, polite and a little hopeful. Its cover shows a black sailing boat with red sails and the words PORT SUNDAY. Steam curls "
     f"up where her white-hot hook touches the oar.",
     "She pushes with both arms until they shake. He does not move. Steam rises from the crossed weapons. He thinks for a moment, then lifts his "
     "map into the picture and shows it to her.",
     line=[("Tamsin", "What are you?", .2, "through clenched teeth"), ("Wherry", "Lost.", 1.95, "honest, a little sad")],
     slot="a thin jagged tear that runs straight up between their faces", at=2.3)
shot(10, 2, 3.0, "The only map", "PRINT", ["wherry"],
     [(0, "The map fills the frame. A thin glowing line runs down it, exactly between PORT and SUNDAY."),
      (.5, "The two halves sag apart like warm wax and slide out of the picture."),
      (.9, "Behind them his eyes are open. All the way. For the first time.")],
     "The map drops like a curtain, then a slow push in on his eyes", "A hiss, paper slumping, then rope pulling tight and one low drum",
     f"Extreme close-up of the eyes and brow of {WHERRY_FACE_AWAKE}. His eyes are wide open for the first time, pupils razor sharp, hard marigold "
     f"light from below. Low in the frame the two halves of his paper map sag apart like warm wax, the cut edges soft and glowing, one half reading "
     f"PORT and the other SUNDAY. The rope round his raised fist is pulled tight and its strands are snapping one by one.",
     "A glowing line melts down the middle of the map. The two halves sag and slide out of the frame like a falling curtain. Behind them his eyes "
     "are wide open, staring straight at us. He does not blink.",
     line=[("Wherry", "That was my only map.", .95, "quiet, no joke in it")], move=("Tamsin", "Melt", .05), at=1.2)

# ================= CLIP 3 : 0:30 - 0:45 =================
shot(11, 3, 2.5, "The street goes out", "PRINT", ["wherry", "weapons"],
     [(0, "He drives the oar into the road with both arms."),
      (.35, "The whole street lifts in one long ripple, like a rug being shaken out. Carts, stalls and lamp posts fly off it and their lamps go "
            "out one by one."),
      (1.7, "Three lamps are still lit, high in the air. One flashes white.")],
     "Low, just behind his shoulder, the street rolls away from us", "Deep wood hit, one huge snap like a carpet, then thousands of stones landing",
     f"{WHERRY_AWAKE}, huge in the left foreground, seen from low behind his shoulder, drives the blade of his oar down into the street with both arms. "
     f"The whole cobbled street lifts away from him in one long, low, square-edged ripple, like a heavy rug being shaken out, all dry stone and "
     f"dust, flinging carts, market stalls and iron lamp posts off its back. High in the air three street lamps are still lit, and one of them is "
     f"flashing white.",
     "He slams the oar into the ground. The whole street lifts in one long ripple and rolls away from the camera like a rug being shaken out. "
     "Carts, stalls and lamp posts fly off it. Three lit lamps tumble high in the air and one flashes white.",
     move=("Wherry", "Low Tide", .35), at=1.25)
shot(12, 3, 3.0, "Three at once", "NIGHT", ["tamsin", "wherry", "weapons"],
     [(.35, "Left lamp: she is out, she swings, she is gone. A cart sags apart like wax."),
      (.95, "Top lamp: the signpost."),
      (1.55, "Right lamp: two cork blocks drop off his vest."),
      (2.0, "Every lamp she leaves goes dark. He looks down at the gap. Behind him, where no light is left, a thin gold ring opens.")],
     "High angle, locked, the picture tips a little on the last cut", "Three glass chimes, each followed by a hiss and a heavy slump",
     f"High angle on a wrecked cobbled square at night. On the right {TAMSIN()}, lands under a tumbling street lamp that is just going dark, pole "
     f"swung all the way through, the white-hot hook leaving one thin bright arc in the air. On the left {WHERRY_AWAKE}. He has "
     f"snapped back just far enough, one heel off the ground: two cork blocks are dropping off the right front of his vest. Behind them a cart, a barrel and a signpost have "
     f"each been cut once and are sagging apart like melting candle wax, the cut edges glowing blue-white. In the darkest corner of the square "
     f"hangs one thin pale-gold ring.",
     "He leans just out of the way, three times. Each time the captain flashes out of a different lamp, swings once and is gone, and that lamp "
     "goes dark. A cart, a barrel and a signpost sag apart like melting wax. Two cork blocks drop off his vest and he looks down at the gap.",
     at=1.75, edit="If the model draws three women, make one take per lamp and cut them together.")
shot(13, 3, 3.5, "Up the tower", "SPLIT", ["wherry", "tamsin", "weapons", "vigil"],
     [(0, "He goes up the clock tower the way he would pole a boat: oar down, push, glide. (Print)"),
      (1.2, "She stabs down at him out of a wall lamp. (Engraving)"),
      (2.3, "His next stroke knocks that lamp off the wall with her still in it. Far below, another district goes dark. (Both)")],
     "Three hard cuts, the first two looking up the wall, the last one looking straight down it at the city far below", "Oar on stone, glass, oar on iron, each higher than the last",
     f"Looking straight down the face of a tall stone clock tower at night, extreme height and foreshortening. On the left {WHERRY_HURT_AWAKE}, "
     f"stands barefoot on the vertical wall and swings his oar like a boatman's pole, knocking an iron wall lamp clean off its bracket. On the "
     f"right {TAMSIN()}, is thrown out of its bursting light, coat strips flying, already turning her pole toward him. Far below them one whole "
     f"district of the city has gone dark, and thin pale-gold rings are opening in it.",
     "He runs up the wall, pushing off with his oar like a boatman. She stabs down at him out of a wall lamp. His next stroke knocks the lamp off "
     "the wall and throws her out into the air.", slot="a jagged tear from the broken lamp down to the bottom of the frame", at=2.75,
     looks="first orange print, then blue engraving, then both, split down the middle")
shot(14, 3, 2.0, "In front of the clock", "SPLIT", ["wherry", "tamsin", "vigil"],
     [(0, "Two solid black shapes rush at each other in front of the huge white clock."),
      (.35, "Contact. One held frame: oar and pole cross in an X, a sliver of white light between them."),
      (.8, "The clock is the biggest lamp in the city, and it goes out. A clean, round darkness grows from the crossing point until only a thin ring is left.")],
     "Dead centre, locked", "Every sound so far in one hit, then the clock stops",
     "Two solid black silhouettes slam towards each other in mid-air, both leaning hard into the blow, in front of an enormous, round, glowing clock face that fills the frame: on the left a broad man "
     "with a top-knot, a bulky vest and a long oar, on the right a tall thin woman with a plaited crown, a coat cut into strips and a long pole. The "
     "oar and the pole cross in an X in the exact centre with a sliver of white light between them, and from that crossing point a clean, perfectly round "
     "black disc is growing over the clock face. The clock has plain strokes, no numerals and no hands. The left half of the dial is flat marigold print, the right half is silver engraving. Perfectly "
     "balanced, iconic poster image.",
     "The two silhouettes hang in the air, oar and pole crossed in an X. Only rope ends and coat strips move. From the crossing point a clean, "
     "round darkness grows over the glowing clock face, until only a thin bright ring is left.",
     slot="a straight vertical line through the centre of the dial", at=.95)
shot(15, 3, 4.0, "The lamps", "NIGHT", ["tamsin", "pip", "vigil"],
     [(0, "Tamsin on the ledge under the dead clock. The bulbs on her chest burst one by one."),
      (.8, "The dark runs outward from the tower, row by row, down to the sea. She understands what they have done."),
      (3.0, "Pip cups the last lit lamp in both hands while shutters slam.")],
     "Slow push past her toward the dying city, then a close-up of two hands", "Lamps popping out like falling dominoes, faster and faster, then one "
     "small flame",
     f"On the right {TAMSIN('bursting one by one')}, stands on the narrow ledge under a huge dead clock face, one hand spread against the dead clock face behind her, and stares down "
     f"at the city on the left in horror. Below her {VIGIL_BELOW}. The only clock tower is the one she stands on. Half of the city is already pitch black: the darkness is spreading outward from the tower, "
     f"row of lamps after row of lamps, toward the sea.",
     "She stares down. Row after row of lamps goes out below her, faster and faster, from the tower down to the sea. The glass bulbs on her chest "
     "strap burst one by one. Then a close-up: the apprentice cups one last tiny lamp in both hands.",
     line=[("Tamsin", "The lamps.", 1.5, "barely a whisper")], at=1.6)

# ================= CLIP 4 : 0:45 - 1:00 =================
shot(16, 4, 3.5, "Rings in the dark", "BLACKOUT", ["wherry", "tamsin", "unlit"],
     [(0, "The square below the tower. One flame. The two of them still face each other, weapons half raised. One gold ring opens above them, and both look up."),
      (1.0, "The flame shrinks to half. Four rings. They step back to back."),
      (2.4, "An ember. Dozens.")],
     "Low wide, locked, nothing hurries but the rings", "Breathing. One low hum is added for every ring",
     f"A city square at night, almost totally black. Low in the frame two people stand close together and look up: "
     f"on the left, nearer to us and half turned away, {WHERRY_HURT_AWAKE}, on the right {TAMSIN(DEAD, 'holding a small, shrinking blue-white flame', 'a short dark steel hook')}. Above them, in pure darkness, hang "
     f"dozens of thin pale-gold rings, different sizes, at different heights, like a sky full of eclipses looking down. Quiet dread.",
     "The two of them slowly step back to back. The small flame shrinks. As it gets darker, thin gold rings open one after another in the black sky above them, until "
     "there are dozens.", slot="one small blue-white flame and the thin pale-gold rings", at=2.2)
shot(17, 4, 3.0, "Out of nowhere", "BLACKOUT", ["unlit", "tamsin", "wherry"],
     [(0, "The same picture, one frame later. Every ring is a face."),
      (.7, "An arm crosses the frame from left to right and takes Tamsin with it."),
      (1.4, "On the far right a stone bridge bursts."),
      (2.1, "The nearest giant has a healed crack up its chest. It is the one he already broke.")],
     "The same locked wide, shoved sideways by the arm", "No warning, full volume on the first frame",
     f"A city square at night, almost totally black. Every thin gold ring in the dark is the edge of a giant's face. Giants crowd shoulder to shoulder between the houses on every side: "
     f"{GIANTS}. The nearest has a healed, jagged scar running up its chest. One enormous arm with a closed stone fist has just swept across the frame from left to right and "
     f"struck Tamsin, a tall woman in a candle-white coat cut into strips. She is flying to the right, the flame on her long black pole pulled "
     f"into a blue-white streak, toward an arched stone bridge that is bursting apart. On the left a broad man in a marigold cork vest with two blocks missing from the right front "
     f"lunges after her, one hand stretched out, mouth open.",
     "Giants are suddenly standing everywhere. One arm sweeps through the picture from left to right, hits the woman and throws her out of the "
     "right side of the frame. A stone bridge on the right bursts. The man on the left is thrown back half a step and reaches after her, too late.",
     slot="the pale-gold rings of the giants' faces and one streak of blue-white flame", at=1.48)
shot(18, 4, 3.5, "Ballast", "BLACKOUT", ["wherry", "tamsin", "unlit", "weapons"],
     [(0, "A fist the size of a house comes down on her and stops. Wherry is under it, the oar across his shoulders like a yoke, sunk to the shins "
          "in stone."),
      (.7, "A star-shaped crack opens in the fist. Slate slides over it and it closes again by itself. Tamsin sees it."),
      (2.9, "He tips the fist off to the left. Dust fills the frame.")],
     "Low, over her shoulder", "Stone groaning under the whole line",
     f"Low angle past a fallen woman in the lower right. In the middle {WHERRY_HURT_AWAKE}. He carries a colossal black slate fist, resting on the shaft of his "
     f"oar, which lies across his shoulders like a yoke. His knees are bent, his bare feet have sunk to the shins into cracked stone, his face is "
     f"completely deadpan. A star-shaped crack glows in the fist above the oar. Lower right, {TAMSIN(DEAD, 'holding one dull blue ember', 'a short dark steel hook')}, lies in "
     f"the rubble and looks up, astonished, not at him but at the crack.",
     "The fist presses down and he sinks another hand's width into the stone without changing his face. A star-shaped crack opens in the fist and "
     "slowly closes again. The woman on the ground watches it. Then he tips the fist off to the left and dust rolls over the picture.",
     line=[("Wherry", "So. Not Port Sunday.", 1.92, "deadpan, slightly out of breath")], move=("Wherry", "Ballast", .15),
     slot="the blazing star-shaped crack in the fist, the pale-gold ring above, one marigold edge along Wherry and one dull blue ember", at=.95)
shot(19, 4, 5.0, "Back to back", "SPLIT", ["wherry", "tamsin", "unlit", "weapons"],
     [(0, "The dust clears. They are already back to back. She strikes her flame and it roars up."),
      (.8, "The line between the two art styles runs dead straight between them. For the first time it holds."),
      (2.6, "Three giants lean in from the top of the frame.")],
     "Slow, straight push in", "The flame lights, and both musical themes play together for the first time",
     f"Back-to-back hero pose in the middle of a ruined square, both facing outward. On the left {WHERRY_HURT_AWAKE}, the oar held low and "
     f"ready. On the right {TAMSIN(DEAD, 'blazing with a tall blue-white flame')}, raised high so it lights her from above. Three giants lean in over "
     f"them from the top of the frame: {GIANTS}. Rubble hangs in the air. Epic, balanced, iconic.",
     "Her flame roars up and her coat strips lift. He shifts his grip on the oar. Three giants lean in from above. The two drawing styles stay on "
     "their own sides of the straight line between the two fighters.",
     line=[("Tamsin", "You crack them. I burn them.", .85, "an order"), ("Wherry", "For a new map.", 3.3, "a deal")],
     slot="one clean, straight vertical line exactly between their backs", at=3.0)

# ================= CLIP 5 : 1:00 - 1:15 =================
shot(20, 5, 3.0, "Crack and burn", "NIGHT", ["wherry", "tamsin", "unlit", "weapons"],
     [(0, "His oar slams a giant's chest. A star-shaped crack opens, and it is already closing. (Print)"),
      (.9, "One white line shoots into the crack just in time."),
      (1.2, "A quarter of a second of nothing."),
      (1.45, "The street lamps inside the giant come on one after another, and it bursts open with the colours of a sunrise. (Night)")],
     "Close on the hit, then a hard cut to the whole giant", "Crack, breath in, bloom",
     f"A giant lit up from the inside: {UNLIT.replace('a few dead street lamps it has swallowed', 'the street lamps it has swallowed')}. All the street lamps stuck in its body are burning warm gold. Sunrise light in rose, marigold and "
     f"turquoise pours out through a star-shaped crack in its chest and through every seam between its plates, which are just starting to drift "
     f"apart. In front of it, small and dark against the light, stand two people: on the left a broad man with a top-knot, his long oar still swung "
     f"through, on the right a tall woman in a coat cut into strips, sliding to a stop on one knee, the flame on her pole blazing.",
     "The oar hits the giant's chest and a star-shaped crack opens. One white line of light shoots into it. A heartbeat of stillness. Then the "
     "street lamps inside the giant come on one after another and it bursts open with sunrise colours.",
     move=("Tamsin", "Pilot Light", 1.45), at=2.2, looks="first orange print, then dark blue with sunrise colours bursting out")
shot(21, 5, 3.5, "Three in one swing", "NIGHT", ["wherry", "tamsin", "unlit", "weapons"],
     [(0, "Her hook catches the rope at his waist and she swings him like a weight on a line."),
      (.6, "One full turn. His oar draws one torn marigold ring and cracks three giants at once."),
      (1.8, "She goes through all three cracks. One, two, three, their chests burst open like sunrise and their black faces drop behind the roofs.")],
     "Low above the roofs, looking up, locked", "Rope snapping tight, three cracks, three blooms in rising notes",
     f"Huge low-angle shot from the rooftops at night. Three giants stand over the houses: {GIANTS}. One swing of his oar has cracked all three in the chest. The left giant is already bursting open, sunrise colours pouring out of its chest, stone blocks and street lamps flying, its black face "
     f"dropping behind the roofs. The middle one is just breaking: Tamsin, a tall woman in a long candle-white coat cut into strips, shoots out of its chest as a "
     f"white streak, hook first. The right one is still whole, with a glowing crack. Large in the foreground {WHERRY_HURT_AWAKE}. He is in full colour, at the end of a tight rope tied to the mast of a weather vane on a spire, at the end of his swing, body stretched in a long curve, the blade of the oar towards us.",
     "He swings in a full circle on the end of a rope, oar at full stretch, and cracks all three giants. The woman in white shoots through the three cracks "
     "as a thin white zig-zag. The giants burst open from inside one after another, from left to right, and sink behind the roofs.",
     move=("Wherry", "Wake + Pilot Light", 1.5), at=2.35, looks="blue engraving with sunrise colours bursting out")
shot(22, 5, 2.5, "The sky leans down", "BLACKOUT", ["unlit", "vigil", "weapons"],
     [(0, "Black sky. A thin gold line lights up from one side of the frame to the other."),
      (.7, "It is the edge of a face, as wide as the city and hanging over it like a lid."),
      (1.2, "The lid comes down onto oar and pole. Their knees give, once, twice. Chimneys snap and the clock tower breaks in the middle.")],
     "Low among the roofs, close behind the two of them", "Everything falls away under one enormous low note, then stone snapping",
     f"Impossible weight. The whole sky is one single giant and it is coming down on the city like the lid of a pot: {SKY}. We look up at the flat black "
     f"face from below, so its gold ring is a huge, wide, flat oval that runs off both sides of the frame. On the highest roof, seen from behind, large in "
     f"the middle of the frame, two people hold it up with their weapons, knees bent, arms shaking: on the left a broad man in a marigold cork vest, black "
     f"hair in a knot, pressing a long wooden oar against the gold edge so hard that it bends; on the right a tall woman in a long candle-white coat, grey-brown "
     f"plait round her head, bracing a long black pole, her small blue-white flame pressed flat. Gold light rims their backs. In front of us a big brick "
     f"chimney cracks. Behind them the clock tower snaps in the middle. Around them lies {VIGIL_DARK}.",
     "The enormous black lid with its gold edge presses down on the oar and the pole. The two people sink to their knees in two jolts, arms shaking. The oar bends. "
     "Chimneys snap, and the clock tower behind them breaks in the middle.",
     slot="one vast pale-gold ring, seen from below as a flat oval, and a band of cold blue haze behind the two people", at=1.8)
shot(23, 5, 2.0, "Not enough light", "BLACKOUT", ["tamsin", "wherry"],
     [(0, "The wind of the falling sky blows her flame out."),
      (.45, "An empty cage and a thread of smoke. For the first time she is afraid."),
      (1.4, "His hand closes on the pole below hers.")],
     "Close-up, locked", "Roaring wind. The flame snaps out. The wind goes on",
     f"Intimate close-up. On the right {TAMSIN_FACE}. She stares at the small iron cage at the top of her black pole. The flame in it has just been "
     f"blown out and one thread of smoke rises from it. She is afraid for the first time. From the left a second hand, big, bare and sun-browned, "
     f"cream rope wound round the forearm, closes on the pole just below her soot-black hand.",
     "The wind pulls at her collar and blows her flame out. The last thread of smoke leaves the empty cage and she stares at it. A big rope-wrapped hand comes in from the left "
     "and closes on the pole below hers.",
     line=[("Tamsin", "Not enough light.", .6, "small, honest")], slot="faint pale-gold ring light from above", at=1.6)
shot(24, 5, 4.0, "Everyone throws", "BLACKOUT", ["pip", "bo", "vigil"],
     [(0, "Pip throws one tiny tin lamp straight up. It hangs."),
      (1.0, "Auntie Bo throws the candle off the wedding cake. Her face does not change."),
      (1.7, "One window throws a lamp. Then a street. Then the whole city throws every lamp it has at the sky.")],
     "Two close shots, then one locked wide up the hill of roofs", "One tin clank and a whoosh. One more. Then thousands, and a choir",
     f"Wide view up a steep hill of rooftops at night: {VIGIL_DARK}. No water in the picture. The clock tower on the right is snapped off and tilting. Across the top hangs the curved gold edge of the falling black sky, with upside-down streets dangling from it. The whole city is throwing: from every open window, balcony, "
     f"stair and chimney people lean out and hurl dented tin lamps with wire handles at the sky with all their strength, like a crowd throwing stones. "
     f"Hundreds of lit lamps are tumbling end over end at every height, eight or ten of them huge and close to us, handle and tin roof clearly visible. In "
     f"the near foreground on the left {PIP}, helmet crooked, hopping on one foot, has just thrown the first one, one arm at full stretch, hand empty.",
     "The apprentice hurls one small lit lamp straight up. Behind him a window throws one. Then a whole street. Then the entire city throws its "
     "lamps at the sky at once. They tumble end over end like thrown stones.",
     slot="the gold edge of the sky at the top and hundreds of small warm gold flames, some near and most far away", at=3.2)

# ================= CLIP 6 : 1:15 - 1:30 =================
shot(25, 6, 2.0, "The stair", "BLACKOUT", ["tamsin", "wherry"],
     [(0, "Every lamp hangs at the top of its throw. One heartbeat. Above them the gold edge of the sky is still coming down."),
      (.3, "Her boot lands on the first. It flares white, goes dark and drops. She is already on the next."),
      (.8, "Below her on a rope, upside down, arms folded: Wherry, mildly concerned.")],
     "Racing straight up with them", "A run of glass notes, climbing",
     f"High above the clouds hundreds of small lit tin lamps hang tumbling in mid-air up the whole height of the frame, just about to fall. Across the top hangs the curved gold edge of the falling black sky, upside-down streets dangling from it. A rising "
     f"zig-zag of white flares marks the lamps she has already used. Near the top right {TAMSIN(DEAD, 'with one small gold lamp inside it')}, springs "
     f"from one lamp to the next. Below her, on the left, halfway up the frame, on a tight rope that runs from one ankle to her waist, hangs {WHERRY_HURT_AWAKE}. He is being hauled up "
     f"feet first, upside down, arms folded, beard pointing at the sky, mildly concerned.",
     "She springs upward from lamp to lamp. Each lamp flares white under her boot, goes dark and drops away. Below her the big man is pulled up by a "
     "rope round one ankle, upside down, arms folded.",
     slot="the gold edge of the sky, hundreds of small warm gold lamps and one zig-zag of white flares", at=1.35,
     edit="Easier to generate: a man falling feet first past the lamps, arms folded. Then turn that clip upside down in the editor.")
shot(26, 6, 1.5, "Above the clouds", "PRINT", ["wherry", "unlit"],
     [(0, "She lets go. Orange floods the whole sky from the tip of his oar."),
      (.4, "One tiny man, oar drawn all the way back, in front of a face as big as the sky. Slate walls full of swallowed houses close in from both sides "
          "like shutters.")],
     "Extreme wide, hanging at the top of the arc", "Every lamp chime in the film stacked into one rising note",
     f"Above a sea of flat cream clouds, seen from behind, {WHERRY_HURT_AWAKE}. He is small, bright cream and vermilion, and hangs in mid-air with the oar "
     f"drawn all the way back behind his head. In front of him the giant's face fills the frame: a perfectly black disc edged with a thin cream ring. From the "
     f"left and the right two enormous walls of black slate close in like shutters, and whole swallowed streets stick out of them sideways, houses, stairs, "
     f"bridges and dead lamps as simple black cut shapes. The city's thrown lamps hang all round him as small cream dots. The whole sky has turned flat, "
     f"blazing marigold. The poster image of the film.",
     "He hangs at the top of the arc with the oar drawn back. Two gigantic slate walls full of houses close in slowly from both sides like shutters. Rope ends and small lamps drift. "
     "The orange sky spreads outward from the tip of his oar.", move=("Wherry", "Landfall", .35), at=1.1)
shot(27, 6, 2.5, "Landfall", "INVERT", ["wherry", "unlit"],
     [(0, "Contact. The picture inverts and holds. No sound at all."),
      (.6, "The sea far below sinks into a bowl and one thin red crack forks across the face from edge to edge."),
      (1.4, "Tamsin goes in as one white line, and every lamp in the sky streams in after her. Colour floods the crack.")],
     "One held frame, then a locked wide", "One hit, then complete silence until the lamps go in",
     "On the left, seen from behind and about a third of the frame tall, a man with a top-knot and a cork-block vest drives the blade of his long oar into a gigantic black disc, just right of its centre, and one forked, jagged vermilion crack races across the whole disc from edge to edge. Torn rings of pressure spread from the point of contact. The crack is the only red thing in the picture. Far below, the sea has been pressed into a bowl. Maximum force, "
     "almost abstract.",
     "The picture holds dead still for half a second. Then one jagged red crack runs across the whole black disc from edge to edge and the sea far "
     "below sinks into a bowl. A thin white line and a stream of small lights rush into the crack, and colour floods out of it.", at=1.05,
     edit="Hold the first frame for 0.6 seconds with no sound. This is the only complete silence after the title.")
shot(28, 6, 3.5, "Morning", "DAWN", ["wherry", "tamsin", "pip", "vigil"],
     [(0, "The black face folds open like shutters. Behind it is the sun."),
      (1.4, "Three of them on the ledge, from behind. Pip has never seen a morning."),
      (3.0, "He lowers his lamp.")],
     "Slow crane up behind them to the horizon", "Birds, then the full theme, both melodies at once",
     f"The first sunrise in a hundred years. The night sky has folded open like tall shutters and a vast golden dawn pours through over a steep stone "
     f"city, now in full colour: rose and turquoise roofs, glittering sea. A thousand small tin lamps are falling back into the water, each one a "
     f"gold splash. The sun is one clean, warm, round disc just above the sea. In the foreground three people stand on the ledge of the clock tower, seen from behind. On the left, nearest to us and cut off by the lower edge, {WHERRY_HURT_AWAKE}. In the middle, "
     f"right at the edge, small, {PIP}, with a tiny tin lamp in his raised hand. On the right "
     f"{TAMSIN(DEAD, 'which is closed, empty and unlit', 'a cold steel hook')}.",
     "The black sky folds open like shutters and sunlight pours in. Small lamps fall into the sea and splash gold. The boy on the ledge slowly "
     "lowers his lamp. Coat strips and rope ends move in the morning wind.",
     line=[("Pip", "What is that?", 1.5, "tiny voice, full of wonder"), ("Tamsin", "Morning.", 2.7, "soft, almost smiling")], at=2.4)
shot(29, 6, 3.5, "Rowing backwards", "DAWN", ["wherry", "tamsin", "pip", "bo"],
     [(0, "On the pier Tamsin points at the rising sun."),
      (.9, "Wherry sits facing it, eyes locked on the sun, and rows with all his strength. The boat shoots off the other way, behind his back."),
      (2.9, "Auntie Bo looks at us.")],
     "Wide, locked, the joke plays in one frame", "Oars and gulls",
     f"Bright morning at a small stone pier, wide comedy framing. On the right {TAMSIN(DEAD, 'which is closed, empty and unlit', 'a cold steel hook')}, stands "
     f"on the pier with one arm stretched out and an open hand, and points at the huge rising sun on the right. Next to her {PIP}, looks left, confused. On the left "
     f"{WHERRY_HURT}. He sits in his small marigold ferryboat facing the sun, eyes locked on it, heaving on a pair of plain oars, so the boat shoots "
     f"away to the left behind his back. His big oar lies across the boat and a new paper map is tucked into his vest. {MAP} Behind him in the boat {BO}, "
     f"stares flatly at us.",
     "He rows hard with two plain oars, staring at the sun, and the boat slides away to the left, backwards. The woman on the pier keeps pointing "
     "right. The boy looks after the boat. The old lady looks at the camera.",
     line=[("Tamsin", "Port Sunday. That way.", .15, "kindly"), ("Pip", "He's rowing backwards.", 1.95, "baffled")], at=2.3)
shot(30, 6, 2.0, "Wrong island, again", "PAPER", ["wherry"],
     [(0, "The framing of shot 1 in a world of cut paper. A paper paw the size of a house is falling. The sign says 1."),
      (.5, "Blue-and-white porcelain and a giant crab claw. The sign says 2."),
      (1.0, "Chalk on a blackboard and a giant goose foot. The sign says 3."),
      (1.5, "Stained glass and a giant whale tail. The sign says 4. Cut straight back to shot 1.")],
     "Exactly the framing of shot 1, four hard cuts", "One whoosh that peaks on the first frame of shot 1",
     f"Low angle up a narrow, steep street built entirely from layered cut paper. A gigantic cut-paper mole in soft teal, taller than the rooftops, with a long pink nose and tiny closed "
     f"eyes, leans over the street, one house-sized pink digging paw with five blunt claws already dropping from the top of the frame. In the middle, a quarter of the frame tall, stands a "
     f"cut-paper version of {WHERRY}. He holds a big map upside down and is completely unaware. The paper lamp post beside him carries a small sign with the number 1. The bottom third of the picture is strips of pale blue paper water that mirror the street and Wherry upside down, with paper bushes and big paper flowers along the lower edge.",
     "The giant mole's paw drops toward him. He turns his map and does not notice.",
     line=[("Wherry", "Huh.", .1, "the same puzzled hum as in shot 2")], card="CHAT DECIDES", at=.3,
     edit="Four pictures, half a second each. Ask for the same layout three more times: painted blue-and-white porcelain with a crab claw and sign 2, "
          "white chalk on a blackboard with a goose foot and sign 3, stained glass with a whale tail and sign 4.")

# ---------- derive times and prompts ----------
SHEETS = [
    dict(id="wherry", name="Wherry", role="The ferryman who is always lost", why="He rows facing the place he wants to reach, so the boat always goes "
         "the other way."),
    dict(id="tamsin", name="Captain Tamsin Tallow", role="Keeper of the lamps", why="She has kept a whole city lit every night for thirty years. She does "
         "not like surprises."),
    dict(id="unlit", name="The Unlit", role="Giants that only exist where it is dark", why="Break one and it closes again. Light one from the inside and it "
         "is gone."),
    dict(id="weapons", name="The oar, the pole and the map", role="Size and shape of everything they carry", why="Attach this whenever a weapon or the map is in the picture."),
    dict(id="pip", name="Pip", role="The apprentice", why="Has never seen a morning."),
    dict(id="bo", name="Auntie Bo", role="The passenger", why="Was only going to a wedding."),
    dict(id="vigil", name="Vigil", role="The city of lamps", why="Where the lamps go out, the giants come in."),
]
LOOK = dict(wherry=WHERRY, tamsin=TAMSIN(), unlit="Each one is a giant " + SLATE, weapons="Both weapons and the map", pip=PIP, bo=BO, vigil=VIGIL)
for s in SHEETS:
    w = LOOK[s["id"]]; w = w.split(", ", 1)[1] if s["id"] in ("wherry", "tamsin", "pip", "bo", "vigil") else w; s["look"] = w[0].upper() + w[1:] + "."
NAMES = {s["id"]: s["name"] for s in SHEETS}
PIC = dict(wherry="Wherry: face, clothes and build", tamsin="Tamsin: face, clothes and build", unlit="the Unlit, the slate giants",
           weapons="the exact size and shape of the oar, the pole and the map", pip="Pip, the apprentice", bo="Auntie Bo, the old lady on the gift box",
           vigil="the city: layout and buildings")
CAST = dict(wherry="Wherry is the broad bearded man in the marigold cork vest with the long wooden oar. He is always on the LEFT.",
            tamsin="Tamsin is the tall woman in the candle-white coat cut into strips, with a plaited crown and a long black lamp pole. She is always on "
                   "the RIGHT.", unlit="The giants are black slate with a gold-edged black disc for a face.")
# ---------- single-shot prompts start on a picture from the middle of the shot, so they carry on from what it already shows ----------
SINGLE = {   # n: motion [, camera [, sound]]
    2: ["He has just turned his map upside down and it stays upside down, the boat's hull at the top. He looks at it for a moment and nods, satisfied. Behind his head "
        "the four giant knuckles come closer. He does not notice."],
    3: ["The fist has already stopped dead against the flat of his oar and stays there. The picture is almost still. Only the rope end at his waist and a few crumbs of "
        "slate move. The thin jagged crack creeps from the giant's knuckles up its arm. The man keeps reading.", None, "Near silence, a few crumbs of slate falling"],
    4: ["He walks toward the camera, folding his map, and never looks back. Behind him the giant is already blown apart: its slabs tumble upward on both sides while a "
        "wave of paving stones tears up the street to the left and right of him. In the last second the slabs begin to slide back together behind his back.", None, "One huge crash of stone right at the start, slabs and paving stones clattering, and bare footsteps that never stop"],
    6: [None, "Low angle on the two of them, locked"],
    7: ["The stone statue is at the far left edge. He is in the middle, facing left toward it, the lamp head on his back on the right. He holds the map out to the statue "
        "and waits politely for an answer. Behind his ear the lamp glass is already blazing white and the black hand presses harder against it from the inside. He does not notice."],
    8: ["The instant of contact. Glass shards fly outward, a ring of force spreads, her coat strips whip forward. He does not move, only his eyes stay on her. The left half stays orange print and the right half stays blue engraving."],
    9: ["She pushes with both arms until they shake. He does not move. Steam rises from the crossed weapons. He thinks for a moment, then tilts the map he is holding toward her."],
    10: ["The map has already melted in two down the middle, its cut edges glowing. The two halves sag and slide out of the bottom of the frame. Behind them his eyes are "
         "wide open, staring straight at us. He does not blink.", "Slow push in on his eyes"],
    11: ["The oar is already in the ground. The street keeps lifting in one long ripple and rolls away from the camera like a rug being shaken out. Carts, stalls and lamp "
         "posts fly off it. Three lit lamps tumble high in the air and one flashes white.", None, "One huge snap like a carpet, then thousands of stones landing"],
    12: ["She has just swung. The lamp above her goes dark and she vanishes in a blink of white light. The two cork blocks that are already in the air drop onto the stones and he looks down at the gap in his vest. A cart, a barrel and a signpost sag apart like melting wax. In the dark corner the thin gold ring slowly opens wider.", "High angle, locked",
         "One glass chime, a hiss and a heavy slump"],
    13: ["He stands on the wall on the left at the end of his stroke. The lamp he has just knocked off falls away on the right and she is thrown out of it into the air, glass "
         "flying, turning her pole toward him. Far below, more of the city goes dark and thin gold rings open.", "Looking straight down the wall at the city, no cuts",
         "Glass bursting, iron falling, wind"],
    14: [None, None, "One enormous hit of wood, iron and breaking glass together, then the ticking of the clock stops"],
    15: ["She stares down. Row after row of lamps goes out below her, faster and faster, from the tower down to the sea. The last glass bulbs on her chest strap burst one by one.",
         "Slow push past her toward the dying city", "Lamps popping out like falling dominoes, faster and faster"],
    16: ["The two of them are already back to back and keep looking up. They press half a step closer together. The small flame shrinks to an ember. As it gets darker, still more thin gold rings open one after another in the "
         "black sky above them."],
    17: ["One giant arm has just hit the woman and she flies out of the right side of the frame, her flame pulled into a streak. The stone bridge on the right bursts apart and "
         "dust rolls. The man on the left stumbles half a step and reaches after her, too late. The giants do not move.", "Locked wide", "Stone bursting, then dust and falling rubble"],
    18: ["The fist presses down and he sinks another hand's width into the stone without changing his face. The star-shaped crack in the fist slowly closes. The woman on the "
         "ground watches it. Then he tips the fist off to the left and dust rolls over the picture."],
    19: ["Her flame keeps roaring and her coat strips lift. He shifts his grip on the oar. The three giants lean in closer from above. The two drawing styles stay on their own "
         "sides of the straight line between the two fighters.", None, "The flame roars, rubble patters down"],
    20: ["The giant is already lit from the inside. The street lamps in its body, all lit already, flare brighter, sunrise light pours through every seam, its plates drift apart, and it bursts "
         "open with sunrise colours. The man and the woman in front stay where they are, small and dark against the light.", "The whole giant, locked", "One breath in, then a deep warm blast"],
    21: ["He hangs on the tight rope at the far end of his swing. The left giant is already bursting. The woman in white shoots out of the middle one and on into the crack in the "
         "right one as a thin white streak. The middle giant, then the right one, burst open from inside and sink behind the roofs.", None, "Rope creaking, then two deep warm blasts, one after the other"],
    22: ["The enormous black lid with its gold edge keeps pressing down on the oar and the pole. The two people sink lower in two jolts, arms shaking. The oar, already bent, bends further. The broken top of the brick chimney in front slides off and the snapped top of the clock tower topples."],
    23: ["Wind pulls at her collar. The last thread of smoke leaves the empty cage and she stares at it. The big rope-wrapped hand on the left tightens on the pole below hers.", None, "Roaring wind"],
    24: ["The whole city keeps throwing its lamps at the sky. They tumble end over end like thrown stones, hundreds of them, some huge and close to us. The boy on the left, who has "
         "just thrown his, watches it go up.", "Locked wide, up the hill of roofs", "Thousands of tin lamps clanking and whooshing upward"],
    26: ["He hangs at the top of the arc with the oar drawn back. Two gigantic slate walls full of houses close in slowly from both sides like shutters. Rope ends and small lamps drift. The sky is already orange from edge to edge and stays that way."],
    27: ["The picture holds dead still for half a second. The jagged red crack grows new branches across the black disc and the sea far below sinks deeper into its bowl. Then a thin "
         "white line and a stream of small lights rush into the crack, and colour floods out of it.", "Locked wide"],
    28: ["The night sky is open and sunlight keeps pouring in. Small lamps fall into the sea and splash gold. The boy on the ledge slowly lowers his lamp. Coat strips and rope ends "
         "move in the morning wind."],
    30: [None, "Exactly the framing of the start frame, locked, no cuts"],
}
# shots made of several pictures: what the storyboard frame does not show, so nobody expects one start frame to give all of it
REST = {6: "the view straight down into the dark street", 12: "her first two strikes", 13: "the run up the wall and the first stab", 15: "the close-up of Pip's hands around the last lamp",
        20: "the oar hitting the chest", 24: "the close-ups of Pip's and Auntie Bo's throws", 30: "the other three worlds"}
# wording for video prompts only: shot numbers and music mean something else there
PSOUND = {7: "A quiet square at night, then one rising glass note", 19: "The flame lights with a deep whoosh", 21: "Rope snapping tight, three cracks, then three deep warm blasts", 24: "One tin clank and a whoosh. One more. Then thousands",
          26: "Hundreds of tiny glass chimes, rising", 28: "Birds, small splashes, a light wind", 30: "One whoosh, loudest on the very last frame"}
PSAY = {30: "a short puzzled hum"}; SSAY = {**PSAY, 2: "a small satisfied hum"}
CLIPCAM = {30: "Exactly the framing of picture 10, locked, no cut inside this shot"}
low = lambda t: t[0].lower() + t[1:]
SUNRISE = ("indigo and slate where it is still dark, blazing sunrise yellow, rose and violet wherever the light bursts out of a giant, strong silhouettes.")
t = 0.0
for s in S:
    s["start"] = round(t, 2); t = round(t + s["d"], 2); s["end"] = t
    style = STYLES[s["style"]].replace("{slot}", s["slot"] or "")
    if s["n"] in (20, 21): style = style.replace("indigo, slate and silver, cold blue-white lamplight, strong silhouettes.", SUNRISE); assert SUNRISE in style
    s["image_prompt"] = f"{IMG_HEAD}\n\n{s.pop('img')}\n\nStyle: {style} {IMG_TAIL}"
    s["gen"] = max(3, int(-(-s["d"] // 1)))                       # shortest clip the tool makes is 3 s
    motion, cam, snd = (SINGLE.get(s["n"], []) + [None] * 3)[:3]; motion, cam, snd = motion or s["motion"], cam or s["camera"], snd or PSOUND.get(s["n"], s["sound"])
    says = " ".join(f'{w} says, {SSAY.get(s["n"], how)}: "{l}"' for (w, l), how in zip(s["line"], s["say"])); s["rest"] = REST.get(s["n"])
    end = "Add no text or captions. Keep the whole crowd of townspeople." if s["n"] == 24 else "Add no text, captions or extra people."
    s["shot_prompt"] = (f"Start exactly on the start frame and carry on from there. Whatever it already shows has already happened: do not repeat it or undo it. {motion} "
                        f"Camera: {low(cam)}. {says + ' ' if says else ''}Sound: {low(snd)}. No music. Full speed, no slow motion. Keep faces, clothes, weapons, "
                        f"left-right positions and the drawing style exactly as in the start frame. {end}")
for c in CLIPS:
    ss = [s for s in S if s["clip"] == c["id"]]
    use = [r for r in ("wherry", "tamsin", "unlit", "weapons", "pip", "bo", "vigil") if any(r in s["refs"] for s in ss)]
    room = 10 - len(ss)
    if len(use) > room: use = sorted(use, key=lambda r: -sum(r in s["refs"] for s in ss))[:room]
    pics = [f"Picture {i + 1} is {PIC[r]}." for i, r in enumerate(use)]
    k = len(use)
    pics.append(f"Pictures {k + 1} to {k + len(ss)} are the storyboard for shots 1 to {len(ss)}: copy their framing, poses and look.")
    rows = []
    for i, s in enumerate(ss):
        a, b = s["start"] - c["start"], s["end"] - c["start"]
        says = " ".join(f'{w} says, {PSAY.get(s["n"], how)}: "{l}"' for (w, l), how in zip(s["line"], s["say"]))
        cam, snd = CLIPCAM.get(s["n"], s["camera"]), PSOUND.get(s["n"], s["sound"])
        rows.append(f"SHOT {i + 1} [{a:.1f} to {b:.1f} s], look of picture {k + i + 1}: {s['look']}. {s['motion']} {says + ' ' if says else ''}Camera: "
                    f"{low(cam)}. Sound: {low(snd)}.")
    cast = {r: CAST[r] for r in use if r in CAST}
    if c["id"] == 1: cast["wherry"] = cast["wherry"].replace("He is always on the LEFT.", "He stands in the middle of the picture, except in shot 3, where he is on the LEFT and the fist comes from the RIGHT.")
    if c["id"] == 2: cast["wherry"] = cast["wherry"].replace("He is always on the LEFT.", "He is always on the LEFT, except in shot 2, where the stone statue is on the left and he stands in the middle.")
    c["pictures"] = [NAMES[r] for r in use] + [f"Frame {s['n']}" for s in ss]
    c["sheets"] = use
    c["prompt"] = "\n\n".join([
        "PICTURES\n" + " ".join(pics),
        "FILM\nHand-drawn 2D anime. " + " ".join(cast.values()),
        "AT THE START\n" + c["state"],
        f"EDIT\n{len(ss)} shots, hard cuts only. Every shot keeps its written length. Action starts on the first frame of each shot. Where a camera line names more "
        "than one view, cut between them inside that shot. Full speed, no slow motion.",
        "\n\n".join(rows),
        "SOUND\nSound effects and the written lines only. No music.",
        "KEEP\nThe same faces, clothes, weapons and left-right positions in every shot. " + ("Whatever breaks stays broken, except the giant, whose slabs slide back together at the end of shot 4." if c["id"] == 1 else "Whatever breaks stays broken.") +
        " No spinning camera and no shaky camera, unless a camera line asks for it. No "
        "captions, no logos, no extra people" + (" except the crowd of townspeople in shot 5." if c["id"] == 5 else ".")])

MOVES = [
    dict(who="Wherry", name="Wake", what="He hits now. The damage arrives a moment later, like the wake behind a boat."),
    dict(who="Wherry", name="Low Tide", what="Oar into the ground. The street goes out from under everyone, like a rug being shaken."),
    dict(who="Wherry", name="Ballast", what="He plants his feet. Whatever hits him pushes him down into the ground, never back."),
    dict(who="Wherry", name="Landfall", what="The finisher. The whole sky turns to print before the swing even starts."),
    dict(who="Tamsin", name="Wick-step", what="She steps into one lit lamp and out of another. The lamp she leaves goes dark."),
    dict(who="Tamsin", name="Melt", what="Her hook is white-hot. What it cuts sags apart like candle wax."),
    dict(who="Tamsin", name="Pilot Light", what="She goes in through a crack as one small flame and lights the giant from inside."),
    dict(who="Tamsin", name="Good Morning", what="Pilot Light, with a whole city's lamps behind it."),
]
LOGLINE = ("A ferryman rows facing the place he wants to reach, so he always lands on the wrong island. On this one the giants only exist in the dark, "
           "and the captain who keeps the lamps lit thinks he is one of them. Their duel puts the lamps out.")
STORY = [
    "Wherry is a ferryman with one passenger, one oar and a terrible sense of direction. He is looking for Port Sunday. He has found Vigil, a city where "
    "every street lamp burns all night, because where it is dark, giants stand.",
    "He breaks one without looking up from his map. Captain Tamsin Tallow, who keeps the lamps, sees a man strolling through the dark and draws the only "
    "sensible conclusion: he must be a giant too. She attacks. Then she melts his only map, and he wakes up.",
    "Their duel is beautiful and stupid. Every exchange costs the city more light, until the biggest lamp of all, the clock, goes out. In the dark, the "
    "rings open. Every ring is a face.",
    "He can crack giants, but they heal. She can burn them, but only from inside. Together it works, until the whole sky leans down and she runs out of "
    "light. So an apprentice throws his lamp at the sky. Then an old lady. Then everyone.",
    "She climbs the falling lamps with him on a rope. He hits the sky. It opens like shutters, and Pip sees his first morning. Then Wherry gets a new map, "
    "sits down facing the sun, and rows with all his strength in the wrong direction.",
]
out = dict(title="Wrong Island", episode="Episode 1: The city of lamps", logline=LOGLINE, story=STORY, seconds=t, clips=CLIPS, shots=S, sheets=SHEETS,
           moves=MOVES, styles=STYLES)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "production.json"), "w") as f:
    json.dump(out, f, indent=1, ensure_ascii=False)

# ---------- self-check ----------
assert t == 90.0, t
assert [s["n"] for s in S] == list(range(1, 31))
for c in CLIPS:
    ss = [s for s in S if s["clip"] == c["id"]]
    assert sum(s["d"] for s in ss) == 15 and ss[0]["start"] == c["start"], c["id"]
    assert len(c["pictures"]) <= 10, c["pictures"]
for s in S:
    assert 0 <= s["picture_at"] < s["d"] and all(0 <= b[0] < s["d"] for b in s["beats"])
    prev = 0
    for (who, txt), at in zip(s["line"], s["line_at"]):
        need = max(.55, len(txt.split()) / 2.6)
        if at < prev or at + need > s["d"] + .02: print("line does not fit:", s["n"], txt, round(at + need, 2), ">", s["d"])
        prev = at + need
print("ok", len(S), "shots", t, "s | single-shot route", sum(s["gen"] for s in S), "s | clip prompt words", [len(c["prompt"].split()) for c in CLIPS],
      "chars", [len(c["prompt"]) for c in CLIPS], "| pictures", [len(c["pictures"]) for c in CLIPS], "| longest image prompt", max(len(s["image_prompt"]) for s in S))
