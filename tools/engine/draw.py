"""Katha Chitra scene engine, part 1: drawings + voices + sounds for ANY episode written as data.

The episode folder only needs episode.json with LINES + SHOTS (see tools/engine/README.md).
No episode code is needed, so a free AI only writes a small list, never Python.
Run (make_episode.sh does it): EP=/tmp/ep EPDIR=episodes/bhagN VOICE_ZIP=/tmp/ep/voice.zip python3 tools/engine/draw.py
"""
import sys, os, json, math, wave, random, subprocess, zipfile, shutil, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [os.path.join(REPO, "template", "lib"), HERE]
import numpy as np, cairo
import chars as C
from chars import person, hexc, fill_stroke, ellipse, poly, OL
import bglib
import spec as SP

B = os.environ.get("EP", "/tmp/ep"); OUT = f"{B}/proj/assets"; os.makedirs(OUT, exist_ok=True)
bglib.OUT = OUT
EPDIR = os.environ["EPDIR"]
EPI = SP.load(os.path.join(EPDIR, "episode.json"))

# ---------------- characters (fixed looks from the character bible) ----------------
C.CHARS["ram"] = dict(fw=0.95, fh=1.0, build=0.98, eye=1.15, nose=0.9, kind="m", skin="#4a68a8", hair="#140c08",
                      tunic="#f2c230", sash="#c0392b", upper="#2f8a4a", lower="#f2c230", hem="#c0392b",
                      crown=True, jewel=True, bare=True, skirt=1.4, mous=None)
C.CHARS["lakshman"] = dict(fw=0.93, fh=1.02, build=0.96, eye=1.08, nose=0.95, browt=1.2, kind="m", skin="#e0a878", hair="#140c08",
                           tunic="#e0552a", sash="#f2c230", upper="#f6f0e2", lower="#e0552a", hem="#f2c230",
                           crown=True, jewel=True, bare=True, skirt=1.4, mous=None)
# yagya rishis (bible): grey jata + saffron robe; black jata + white robe; both deer skin, rudraksha, tilak
C.CHARS["rishi_saffron"] = dict(C.CHARS["vasishtha"], fw=1.0, fh=1.0, stoop=0.1, age=2, hair="#9a9a9a", jatabun="#9a9a9a", beard="#b0b0b0",
                                mous="#b0b0b0", tunic="#e8902a", lower="#f2a03a", hem="#c0392b", ajina="#d8b07a")
C.CHARS["rishi_white"] = dict(C.CHARS["vasishtha"], fw=0.92, fh=1.06, stoop=0.0, age=1, hair="#1a0f0a", jatabun="#1a0f0a", beard="#2a1a10",
                              mous="#2a1a10", beardlen=1.2, tunic="#f6f0e2", lower="#f6f0e2", hem="#8a5a2a", ajina="#d8b07a")
# rakshasas (bible): Maricha blue skin, black clothes, red sash; Subahu maroon skin, dark beard, heavier, orange sash
C.CHARS["maricha"] = dict(fw=1.05, fh=1.05, build=1.15, eye=1.1, nose=1.1, browt=1.8, kind="m", skin="#3a5aa8", hair="#0c0b10",
                          tunic="#1a1a1e", sash="#c0392b", upper="#1a1a1e", lower="#1a1a1e", hem="#c0392b", jewel=True, bare=True,
                          skirt=1.4, mous="#0c0b10")
C.CHARS["subahu"] = dict(fw=1.12, fh=1.0, build=1.3, belly=1.2, eye=1.05, nose=1.15, browt=1.8, kind="m", skin="#7a2a2a", hair="#0c0b10",
                         tunic="#1a1a1e", sash="#e8902a", upper="#1a1a1e", lower="#1a1a1e", hem="#e8902a", jewel=True, bare=True,
                         skirt=1.4, mous="#0c0b10", beard="#0c0b10")
for k, v in EPI.get("NEW_CHARS", {}).items():          # new characters described as data (colours, size, glow)
    C.CHARS[k] = {kk: vv for kk, vv in v.items() if kk not in SP.NEWCHAR_META}

KS = 2.4615
ARMS = {"stand": (-0.28, 0.9, 0.28, -0.9), "namaste": (-0.3, 1.75, 0.3, -1.75), "talk": (-0.28, 0.9, 0.25, 1.45),
        "bless": (-0.28, 0.9, 0.42, 2.2), "point": (-0.28, 0.9, 1.25, 0.25), "raise": (-0.28, 0.9, 0.42, 2.2),
        "dukh": (-0.4, 1.2, 0.3, -2.0), "walk": (0.12, 0.05, -0.12, -0.05), "sit": (-0.3, 1.75, 0.3, -1.75),
        "bow": (-0.3, 1.75, 0.3, -1.75), "angry": (0.6, 0.9, -0.6, -0.9)}
HANDS = {"stand": ("relaxed", "relaxed"), "walk": ("relaxed", "relaxed"), "talk": ("relaxed", "open"), "bless": ("relaxed", "open"),
         "point": ("relaxed", "point"), "raise": ("relaxed", "open"), "namaste": ("join", "join"), "sit": ("join", "join"),
         "bow": ("join", "join"), "angry": ("fist", "fist"), "dukh": ("seena", "seena")}
HSCALE = 0.8                       # haath pehle se chhote (bade dastane jaise na lagein)
JOIN_POSES = ("namaste", "sit", "bow")


def join_arms(who):
    """Namaste: har character ke kandhe ki chaudai ke hisaab se kohni mod kar dono kalaiyan seene ke beech (cross nahi)."""
    H = 520; u = H / 5.0
    dummy = cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32, 560, 760))
    piv = person(dummy, who, 280, 730, H, arms=(0, 0, 0, 0))["pivots"]
    out = []
    for k, side in enumerate((-1, 1)):
        sx, sy = piv[k][0], piv[k][1]
        L1, L2 = 0.75 * u, 0.7 * u
        dx, dy = 280 + side * 0.035 * u - sx, piv[0][1] + 0.80 * u - sy
        d = max(abs(L1 - L2) + 1, min(L1 + L2 - 1, math.hypot(dx, dy)))
        base = math.atan2(dx, dy); a = math.acos((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))
        def score(a1): return math.cos(a1) * L1 + 0.45 * side * math.sin(a1) * L1      # kohni neeche aur halki bahar
        a1 = max((base + a, base - a), key=score)
        a2 = math.atan2(dx - math.sin(a1) * L1, dy - math.cos(a1) * L1) - a1
        out += [a1, (a2 + math.pi) % (2 * math.pi) - math.pi]
    return tuple(out)


def wrist_rel(who, style, side):
    """Kalai ka mod: haath ki disha, baanh ke aage wale hisse ke muqable. side -1 baayan, +1 daayan."""
    if style == "join":
        ja = join_arms(who); i = 0 if side < 0 else 2
        want = math.pi + side * 0.03 if side < 0 else -math.pi + side * 0.03
        return (want - (ja[i] + ja[i + 1]) + math.pi) % (2 * math.pi) - math.pi
    if style == "open":
        return 0.35 * side
    if style == "relaxed":
        return -0.45 if side < 0 else 0.45
    if style == "seena":
        return -0.45 if side < 0 else -0.65
    return 0.0
MOUTHS = ["X", "A", "B", "E", "O", "M"]


def horns_fangs(c, x, top, u):
    """Rakshasa marks (character bible): horns on the head, two fangs."""
    hy = top + 0.5 * u
    for s in (-1, 1):
        c.move_to(x + s * 0.32 * u, hy - 0.42 * u); c.curve_to(x + s * 0.55 * u, hy - 0.8 * u, x + s * 0.62 * u, hy - 1.0 * u, x + s * 0.5 * u, hy - 1.2 * u)
        c.curve_to(x + s * 0.4 * u, hy - 0.95 * u, x + s * 0.25 * u, hy - 0.7 * u, x + s * 0.16 * u, hy - 0.5 * u); c.close_path()
        fill_stroke(c, "#e8dcc0", 3)
        poly(c, [(x + s * 0.07 * u, hy + 0.2 * u), (x + s * 0.11 * u, hy + 0.34 * u), (x + s * 0.15 * u, hy + 0.2 * u)]); fill_stroke(c, "#ffffff", 2)


def glow(c, x, hy, u, kind):
    if kind == "gold":     # devta: golden rays + glow
        c.save(); c.translate(x, hy)
        for k in range(24):
            c.rotate(math.pi * 2 / 24); c.move_to(-0.06 * u, 0); c.line_to(0.06 * u, 0); c.line_to(0, -(1.35 + 0.25 * (k % 2)) * u); c.close_path()
            c.set_source_rgba(1, 0.85, 0.3, 0.55); c.fill()
        c.restore()
        g = cairo.RadialGradient(x, hy + 1.5 * u, 0.4 * u, x, hy + 1.5 * u, 3.0 * u)
        g.add_color_stop_rgba(0, 1, 0.92, 0.5, 0.6); g.add_color_stop_rgba(1, 1, 0.8, 0.2, 0); c.set_source(g); c.paint()
    elif kind == "dark":   # rakshasa: dark red-black glow
        g = cairo.RadialGradient(x, hy + 1.5 * u, 0.4 * u, x, hy + 1.5 * u, 3.0 * u)
        g.add_color_stop_rgba(0, 0.55, 0.05, 0.05, 0.6); g.add_color_stop_rgba(1, 0.1, 0, 0, 0); c.set_source(g); c.paint()


PIV = {}


def draw_state(file, who, pose="stand", face="neutral", look=0.0, mouth="X", blink=False, shadow=False, walk=None, big=False, part="all", hstyle="relaxed", side=0, spin=0.0):
    meta = SP.char_meta(who, EPI)
    big = big or meta.get("big", False)
    CW, CH, HS = (680, 900, 650) if big else (560, 760, 520)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(CW * KS), int(CH * KS)); c = cairo.Context(s); c.scale(KS, KS)
    x, feet = CW / 2, CH - 30
    H = HS * C.CHARS[who].get("tall", 1.0); u = H / 5.0; top = feet - H
    if not shadow and meta.get("glow") and part in ("all", "body"):
        glow(c, x, top + 0.5 * u, u, meta["glow"])
    if who in ("ram", "lakshman") and part in ("all", "body"):
        bglib.bow_back(c, x, feet - HS, HS / 5); bglib.quiver(c, x, feet - HS, HS / 5)
    C.SPIN = spin
    C.WALK = walk
    C.SIDE = side if walk is not None else 0
    arms = join_arms(who) if pose in JOIN_POSES else ARMS.get(pose, ARMS["stand"])
    pair = (hstyle, hstyle) if part not in ("all", "body") else HANDS.get(pose, ("relaxed", "relaxed"))
    rel = [wrist_rel(who, pair[0], -1), wrist_rel(who, pair[1], 1)]
    if part in ("all", "body"):                  # poora chitra: haath ki disha = baanh + kalai ka mod
        wr = [arms[0] + arms[1] + rel[0], arms[2] + arms[3] + rel[1]]
    else:                                        # alag tukda seedha latka banta hai; ghumane par mod wahi rehta hai
        wr = rel
    hand = tuple("relaxed" if h == "seena" else h for h in pair)
    info = person(c, who, x, feet, HS, pose="sit" if pose == "sit" else "stand", arms=arms, mouth=mouth,
           blink=blink, emo=face, look=look, bow=1.0 if pose == "bow" else 0.0,
           turn=(1.0 if look > 0.4 else -1.0 if look < -0.4 else 0.0) if (pose != "sit" and walk is None) else None,
           hand=hand, part=part, wrist=None if walk is not None else wr, hscale=HSCALE)
    if part != "all" or who not in PIV:      # jod ki jagah sirf seedhe latke tukdon se; poori tasveer (cover) ise badal na de, warna kohni toot jaati hai
        PIV[who] = {"scale": (1.0), "cw": CW, "namaste": [float(v) for v in join_arms(who)], "piv": [list(map(float, t)) for t in info["pivots"]], "head": list(map(float, info["headpiv"]))}
    C.WALK = None; C.SIDE = 0; C.SPIN = 0.0
    if meta.get("rakshas") and part in ("all", "body"):
        horns_fangs(c, x, top, u)
    if shadow:   # first entry of a rakshasa: black shadow with glowing red eyes
        c.set_operator(cairo.OPERATOR_ATOP); c.set_source_rgb(0.03, 0.01, 0.01); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
        for ex in (-0.16, 0.16):
            eg = cairo.RadialGradient(x + ex * u, top + 0.45 * u, 1, x + ex * u, top + 0.45 * u, 0.22 * u)
            eg.add_color_stop_rgba(0, 1, 0.2, 0.05, 1); eg.add_color_stop_rgba(1, 1, 0, 0, 0)
            c.set_source(eg); c.arc(x + ex * u, top + 0.45 * u, 0.22 * u, 0, 6.3); c.fill()
            c.set_source_rgb(1, 0.25, 0.05); ellipse(c, x + ex * u, top + 0.45 * u, 0.08 * u, 0.04 * u); c.fill()
    s.write_to_png(f"{OUT}/{file}.png")


# ---------------- backgrounds ----------------
WW, WH, K = 1360, 1660, 2
def canvas():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, WW * K, WH * K); c = cairo.Context(s); c.scale(K, K); return s, c

def hut(c, x, y, w):
    poly(c, [(x - w, y), (x - w, y - 0.8 * w), (x + w, y - 0.8 * w), (x + w, y)]); fill_stroke(c, "#c9955a", 4)
    poly(c, [(x - 1.25 * w, y - 0.75 * w), (x, y - 1.7 * w), (x + 1.25 * w, y - 0.75 * w)]); fill_stroke(c, "#a8823a", 4)
    c.set_source_rgb(*hexc("#7a5a2a")); c.set_line_width(3)
    for k in range(1, 6):
        c.move_to(x - 1.25 * w + k * 0.42 * w, y - 0.75 * w); c.line_to(x, y - 1.7 * w); c.stroke()
    poly(c, [(x - 0.25 * w, y), (x - 0.25 * w, y - 0.5 * w), (x + 0.25 * w, y - 0.5 * w), (x + 0.25 * w, y)]); fill_stroke(c, "#3a2414", 3)

def yagya_kund(c, x, y, w=150, fire=True):
    poly(c, [(x - w, y), (x - 0.8 * w, y - 0.35 * w), (x + 0.8 * w, y - 0.35 * w), (x + w, y)]); fill_stroke(c, "#b5562e", 4)
    for k in range(5):
        c.rectangle(x - w + k * 0.4 * w, y - 0.12 * w, 0.4 * w, 0.12 * w); fill_stroke(c, "#e8b730" if k % 2 else "#c0392b", 2)
    if fire:
        for dx, hh, col in ((-0.3, 0.9, "#e0552a"), (0.3, 0.85, "#e0552a"), (0, 1.25, "#f6a623"), (0, 0.7, "#ffe27a")):
            c.move_to(x + (dx - 0.25) * w, y - 0.35 * w)
            c.curve_to(x + (dx - 0.3) * w, y - 0.8 * w, x + dx * w, y - hh * w, x + dx * w, y - (hh + 0.2) * w)
            c.curve_to(x + dx * w, y - hh * w, x + (dx + 0.3) * w, y - 0.8 * w, x + (dx + 0.25) * w, y - 0.35 * w); c.close_path()
            fill_stroke(c, col, 3)

def bg_ashram(file, kund=True):
    """Rishis' ashram in the forest: huts, tulsi, a yagya kund with fire in the middle."""
    rnd = random.Random(13); s, c = canvas()
    g = cairo.LinearGradient(0, 0, 0, 1100); g.add_color_stop_rgb(0, *hexc("#9cc9e0")); g.add_color_stop_rgb(1, *hexc("#f6dca8")); c.set_source(g); c.paint()
    bglib.folk_sun(c, 1120, 180, 80)
    for x, y, sc in ((280, 200, 100), (650, 140, 70)): bglib.swirl_cloud(c, x, y, sc)
    for y, sc, col, leaf, n in [(1000, 300, "#5f9a4a", "#3f7a34", 7), (1150, 340, "#4a8a3e", "#2f6a2a", 6)]:
        for k in range(n):
            bglib.tree(c, rnd, -60 + k * ((WW + 120) / (n - 1)) + rnd.uniform(-40, 40), y, sc * rnd.uniform(0.9, 1.1), col, leaf)
    for x, w in ((170, 120), (1190, 130)): hut(c, x, 1290, w)
    bglib.ground(c, rnd, 1380, "#9a7a4a", "#d9b47a", "#5a7a2a")
    if kund: yagya_kund(c, 680, 1500, 130)
    for x in ((430, 930) if kund else ()):   # tulsi on a small chaura
        c.rectangle(x - 45, 1430, 90, 60); fill_stroke(c, "#c0392b", 3)
        for k in range(7):
            ellipse(c, x + (k - 3) * 11, 1395 - abs(k - 3) * 8, 13, 22); fill_stroke(c, "#2f7a3a", 2)
    s.write_to_png(f"{OUT}/{file}.png")

def bg_river(file):
    """Folk river bank (Ganga / Sarayu / Shon): fish-scale waves, boat, trees on both banks."""
    rnd = random.Random(17); s, c = canvas()
    g = cairo.LinearGradient(0, 0, 0, 900); g.add_color_stop_rgb(0, *hexc("#8fc7e0")); g.add_color_stop_rgb(1, *hexc("#f6e2b0")); c.set_source(g); c.paint()
    bglib.folk_sun(c, 1080, 170, 75); bglib.swirl_cloud(c, 300, 170, 90)
    for k in range(9):
        bglib.tree(c, rnd, -40 + k * 175, 860, 220 * rnd.uniform(0.85, 1.1), "#4a8a3e", "#2f6a2a")
    c.rectangle(0, 860, WW, 460); c.set_source_rgb(*hexc("#3f8fc0")); c.fill()
    for row in range(9):          # fish-scale waves
        y = 890 + row * 48
        for k in range(-1, 30):
            c.arc(k * 52 + (26 if row % 2 else 0), y, 26, math.pi, 2 * math.pi)
            c.set_source_rgb(*hexc("#bfe3f2" if row % 2 else "#e8f6fb")); c.set_line_width(4); c.stroke()
    c.move_to(0, 860); c.line_to(WW, 860); c.set_source_rgb(*OL); c.set_line_width(4); c.stroke()
    bx, by = 980, 1020   # small boat
    c.move_to(bx - 130, by); c.curve_to(bx - 90, by + 50, bx + 90, by + 50, bx + 130, by); c.close_path(); fill_stroke(c, "#8a4a22", 4)
    c.move_to(bx, by); c.line_to(bx, by - 130); c.set_source_rgb(*OL); c.set_line_width(5); c.stroke()
    poly(c, [(bx + 4, by - 125), (bx + 90, by - 40), (bx + 4, by - 40)]); fill_stroke(c, "#f6f0e2", 3)
    bglib.ground(c, rnd, 1320, "#8a6a3a", "#d9b47a", "#5a7a2a")
    s.write_to_png(f"{OUT}/{file}.png")

def bg_palace(file):
    """Royal darbar: raised throne under a chhatra, cusped arches, diamond pillars, marigold torans, rangoli."""
    s, c = canvas()
    g = cairo.LinearGradient(0, 0, 0, WH); g.add_color_stop_rgb(0, *hexc("#7a1f2b")); g.add_color_stop_rgb(1, *hexc("#3a0e14")); c.set_source(g); c.paint()
    for k in range(4):   # cusped arches with a warm glow inside
        x = 170 + k * 340; c.move_to(x - 130, 1300); c.line_to(x - 130, 520)
        for j in range(5): c.arc(x - 104 + j * 52, 520 - 26 * math.sin(math.pi * (j + 0.5) / 5), 26, math.pi, 2 * math.pi)
        c.line_to(x + 130, 1300); c.close_path(); fill_stroke(c, "#f3c977", 5)
    for x in range(0, WW + 1, 340):   # diamond pillars
        c.rectangle(x - 34, 380, 68, 940); fill_stroke(c, "#c0392b", 4)
        for y in range(420, 1300, 80): poly(c, [(x, y), (x + 24, y + 40), (x, y + 80), (x - 24, y + 40)]); fill_stroke(c, "#e8b730", 3)
    c.rectangle(0, 330, WW, 60); fill_stroke(c, "#e8b730", 4)
    for k in range(28):   # marigold toran
        c.arc(25 + k * 50, 410 + 18 * math.sin(k), 16, 0, 6.3); fill_stroke(c, "#f6a623" if k % 2 else "#e0552a", 2)
    tx, ty = 680, 1180   # throne on steps under a royal umbrella
    for k in range(3): c.rectangle(tx - 260 + k * 40, ty + 110 - k * 40, 520 - k * 80, 40); fill_stroke(c, "#e8b730", 4)
    c.rectangle(tx - 120, ty - 200, 240, 200); fill_stroke(c, "#c0392b", 5)
    poly(c, [(tx - 140, ty - 200), (tx, ty - 330), (tx + 140, ty - 200)]); fill_stroke(c, "#e8b730", 5)
    poly(c, [(tx - 230, ty - 470), (tx, ty - 560), (tx + 230, ty - 470)]); fill_stroke(c, "#f6f0e2", 5)
    c.move_to(tx, ty - 470); c.line_to(tx, ty - 330); c.set_source_rgb(*OL); c.set_line_width(6); c.stroke()
    c.rectangle(0, 1320, WW, WH - 1320); c.set_source_rgb(*hexc("#c98a4a")); c.fill()
    for k in range(7):   # rangoli on the floor
        x = 100 + k * 195
        for r, col in ((70, "#c0392b"), (50, "#f2c230"), (30, "#2f8a4a")): ellipse(c, x, 1500, r, r * 0.4); fill_stroke(c, col, 3)
    s.write_to_png(f"{OUT}/{file}.png")


def bg_kurukshetra(file):
    """Kurukshetra at dusk (Mahabharat): red-orange sky, big setting sun, dark hills, scorched ground, arrows stuck in the soil,
    a broken chariot wheel, a fallen flag and the far camp-fires. Folk-art outlines like the other backgrounds (no blood, no bodies)."""
    rnd = random.Random(23); s, c = canvas()
    g = cairo.LinearGradient(0, 0, 0, 1100)
    g.add_color_stop_rgb(0, *hexc("#4a2a6a")); g.add_color_stop_rgb(0.45, *hexc("#c4476a")); g.add_color_stop_rgb(1, *hexc("#f59a3c"))
    c.set_source(g); c.paint()
    bglib.glowdisc(c, 1000, 900, 330, hexc("#ffd37a"), 0.55)
    c.arc(1000, 900, 120, 0, 6.3); fill_stroke(c, "#ffe9a8", 5)
    for x, y, sc in ((260, 300, 110), (760, 200, 85)): bglib.swirl_cloud(c, x, y, sc, col="#e7a3b8")
    for (x0, hgt, col) in ((-100, 260, "#6a2f55"), (500, 340, "#58264a")):     # far dark hills
        c.move_to(x0, 1180); c.curve_to(x0 + 250, 1180 - hgt, x0 + 700, 1180 - hgt, x0 + 1000, 1180); c.close_path(); fill_stroke(c, col, 4)
    for k in range(9):                                                         # silhouette of the far army: spears + flags
        x = 60 + k * 150 + rnd.uniform(-20, 20)
        c.move_to(x, 1190); c.line_to(x, 1190 - rnd.uniform(110, 190)); c.set_source_rgb(*hexc("#2a1030")); c.set_line_width(7); c.stroke()
        if k % 3 == 0: poly(c, [(x, 1010), (x + 60, 1030), (x, 1055)]); fill_stroke(c, "#8e1b2b", 3)
    for x in (140, 520, 1180):                                                 # far camp-fires
        bglib.glowdisc(c, x, 1215, 70, hexc("#ffb347"), 0.6)
        poly(c, [(x - 22, 1235), (x, 1170), (x + 22, 1235)]); fill_stroke(c, "#f2711c", 3)
    c.rectangle(0, 1240, WW, WH - 1240); g2 = cairo.LinearGradient(0, 1240, 0, WH)
    g2.add_color_stop_rgb(0, *hexc("#8a4a3a")); g2.add_color_stop_rgb(1, *hexc("#4a2418")); c.set_source(g2); c.fill()
    c.move_to(0, 1240); c.line_to(WW, 1240); c.set_source_rgb(*OL); c.set_line_width(5); c.stroke()
    for k in range(40):                                                        # soil cracks / stones
        x = rnd.uniform(0, WW); y = rnd.uniform(1290, 1620); ellipse(c, x, y, rnd.uniform(8, 20), rnd.uniform(4, 9)); fill_stroke(c, "#6a3326", 2)
    for k in range(16):                                                        # arrows standing in the ground, leaning
        x = rnd.uniform(40, WW - 40); y = rnd.uniform(1300, 1600); a = rnd.uniform(-0.5, 0.5); ln = rnd.uniform(110, 190)
        tx, ty = x + ln * math.sin(a), y - ln * math.cos(a)
        c.move_to(x, y); c.line_to(tx, ty); c.set_source_rgb(*OL); c.set_line_width(9); c.stroke_preserve(); c.set_source_rgb(*hexc("#d9b47a")); c.set_line_width(5); c.stroke()
        for d in (-1, 1):
            poly(c, [(tx, ty), (tx + d * 16 * math.cos(a) - 10 * math.sin(a), ty + d * 16 * math.sin(a) - 22 * math.cos(a)), (tx - 6 * math.sin(a), ty + 18 * math.cos(a))]); fill_stroke(c, "#c0392b", 2)
    wx, wy, r = 230, 1560, 110                                                 # broken chariot wheel lying in front
    ellipse(c, wx, wy, r, r * 0.55); fill_stroke(c, "#8a5a2a", 6)
    ellipse(c, wx, wy, r * 0.82, r * 0.42); fill_stroke(c, "#6a3326", 3)
    for k in range(8):
        a = k * math.pi / 4; c.move_to(wx, wy); c.line_to(wx + r * 0.82 * math.cos(a), wy + r * 0.42 * math.sin(a)); c.set_source_rgb(*OL); c.set_line_width(7); c.stroke()
    ellipse(c, wx, wy, r * 0.2, r * 0.11); fill_stroke(c, "#e8b730", 3)
    c.move_to(1060, 1530); c.line_to(1260, 1500); c.set_source_rgb(*OL); c.set_line_width(9); c.stroke()    # fallen flag pole + cloth
    poly(c, [(1060, 1530), (1010, 1560), (1100, 1580)]); fill_stroke(c, "#e8b730", 3)
    s.write_to_png(f"{OUT}/{file}.png")

BG_FUNCS = {"morning": bglib.bg_morning, "divine": bglib.bg_divine, "cloudvan": bglib.bg_cloudvan,
            "ghorvan": lambda f: bglib.forest(f), "ashram": bg_ashram, "ashram_soona": lambda f: bg_ashram(f, kund=False), "river": bg_river, "palace": bg_palace, "kurukshetra": bg_kurukshetra}

def _plate(name, fallback):
    """3D set se bani tasveer (tools/engine/plates/<name>.png, banane ka tareeka make_plate.py) ho to wahi background; nahi to purana banaya hua."""
    def f(file):
        pth = os.path.join(HERE, "plates", name + ".png")
        if os.path.exists(pth):
            import shutil; shutil.copy(pth, f"{OUT}/{file}.png")
        else:
            fallback(file)
    return f
BG_FUNCS["divine"] = _plate("hall", BG_FUNCS["divine"])

# ---------------- what has to be drawn (from the shot list) ----------------
for bg in sorted({sh["bg"] for sh in EPI["SHOTS"]} | {EPI["COVER"]["bg"]}):
    BG_FUNCS[bg](f"bg_{bg}")
print("backgrounds ok")

done = set()
for key, st in SP.all_states(EPI).items():
    if key in done: continue
    draw_state(key, **st); done.add(key)
for _sh in EPI["SHOTS"]:
    for _fx in _sh.get("fx", []):
        if _fx.get("type") == "headfly" and "fx_head" not in done:       # kata hua sir (sirf chehra), udne ke liye
            _s = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(300 * KS), int(300 * KS)); _c = cairo.Context(_s); _c.scale(KS, KS)
            C.face(_c, C.CHARS[SP.kit_name(_fx["from"])], 150, 140, 105, "X", False, "shock", 0.0, 0.0)
            _s.write_to_png(f"{OUT}/fx_head.png"); done.add("fx_head")
json.dump(PIV, open(f"{OUT}/pivots.json", "w"))
print("characters:", len(done), "pictures")

def surf(w, h): s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); return s, cairo.Context(s)
s, c = surf(520, 640); bglib.glowdisc(c, 260, 320, 260, (1, 0.75, 0.2), 0.6); s.write_to_png(f"{OUT}/q_glow.png")
s, c = surf(300, 120)
for bx, by, sc in ((40, 60, 1.0), (140, 30, 0.8), (230, 75, 0.9)):
    c.move_to(bx - 30 * sc, by - 8 * sc); c.curve_to(bx - 15 * sc, by - 20 * sc, bx - 5 * sc, by - 5 * sc, bx, by)
    c.curve_to(bx + 5 * sc, by - 5 * sc, bx + 15 * sc, by - 20 * sc, bx + 30 * sc, by - 8 * sc)
    c.set_source_rgb(0.25, 0.18, 0.12); c.set_line_width(6 * sc); c.stroke()
s.write_to_png(f"{OUT}/birds.png")

# ---------------- aage ki parat (naya style, STYLE "full"): khambe + haar / patte; sirf ye kinaron par, beech khaali ----------------
import math
def _line_fill(c, fill, w=7, line="#3a1a08"):
    c.set_source_rgb(*fill); c.fill_preserve(); c.set_source_rgb(*[int(line[i:i + 2], 16) / 255 for i in (1, 3, 5)]); c.set_line_width(w); c.stroke()
def fg_temple():
    s, c = surf(1360, 1660)
    for cx in (200, 1160):
        c.rectangle(cx - 52, 110, 104, 1440); _line_fill(c, (0.94, 0.69, 0.13))
        c.rectangle(cx - 52, 110, 26, 1440); c.set_source_rgba(0.75, 0.45, 0.05, 0.55); c.fill()
        for yy in range(260, 1450, 220):
            c.rectangle(cx - 60, yy, 120, 26); _line_fill(c, (0.78, 0.16, 0.14), 6)
        c.rectangle(cx - 82, 40, 164, 90); _line_fill(c, (0.78, 0.16, 0.14))
        c.rectangle(cx - 68, 0, 136, 50); _line_fill(c, (0.94, 0.69, 0.13))
        c.rectangle(cx - 80, 1550, 160, 110); _line_fill(c, (0.78, 0.16, 0.14))
    n = 15                                           # genda phool ka haar: do khambon ke beech jhulta hua
    for i in range(n + 1):
        u = i / n; x = 200 + 960 * u; y = 150 + 120 * math.sin(math.pi * u)
        c.arc(x, y, 26, 0, 6.3); _line_fill(c, (0.97, 0.55, 0.10) if i % 2 else (0.99, 0.74, 0.12), 5)
        c.arc(x, y, 9, 0, 6.3); c.set_source_rgb(0.62, 0.2, 0.05); c.fill()
    s.write_to_png(f"{OUT}/fg_temple.png")
def fg_nature():
    s, c = surf(1360, 1660)
    for sx, dirn in ((150, 1), (1210, -1)):
        for k in range(7):                           # upar se latakte patte
            a_ = dirn * (0.25 + 0.16 * k); x = sx + dirn * k * 34; y = -20
            c.save(); c.translate(x, y); c.rotate(a_); c.scale(1, 1)
            c.move_to(0, 0); c.curve_to(60, 90, 50, 250 + 40 * (k % 3), 0, 330 + 30 * (k % 2)); c.curve_to(-50, 250, -60, 90, 0, 0)
            _line_fill(c, (0.12, 0.42, 0.24) if k % 2 else (0.18, 0.55, 0.30), 6); c.restore()
        for k in range(9):                           # neeche ghaas ke gucche
            x = sx + dirn * (k * 30 - 60); base = 1660
            c.move_to(x - 22, base); c.curve_to(x - 10, base - 90, x + dirn * 12, base - 150 - 14 * (k % 4), x + dirn * 26, base - 170 - 10 * (k % 3))
            c.curve_to(x + 22, base - 100, x + 30, base - 40, x + 24, base); _line_fill(c, (0.20, 0.60, 0.28), 5)
        for k in range(3):
            fx = sx + dirn * (k * 62 - 10); fy = 1560 - 22 * k
            c.arc(fx, fy, 24, 0, 6.3); _line_fill(c, (0.88, 0.20, 0.20), 5); c.arc(fx, fy, 8, 0, 6.3); c.set_source_rgb(1, 0.85, 0.2); c.fill()
    s.write_to_png(f"{OUT}/fg_nature.png")
fg_temple(); fg_nature()

def fx_dog():   # Bhairava ka vahan: kaala kutta (side se, daayein dekhta), laal phoolon ki mala
    s, c = surf(420, 300)
    K = (0.09, 0.08, 0.10)
    def part(fn, w=6):
        fn(); _line_fill(c, K, w)
    for lx, up in ((92, 0), (150, 1), (262, 1), (320, 0)):      # chaar taangein
        c.rectangle(lx - 15, 170 + 8 * up, 30, 100 - 8 * up); _line_fill(c, K if up else (0.16, 0.14, 0.17), 6)
        c.rectangle(lx - 19, 262, 44, 20); _line_fill(c, K, 6)
    c.move_to(70, 150); c.curve_to(60, 120, 90, 100, 130, 108); c.curve_to(230, 95, 320, 100, 345, 135)   # peeth ka ghera
    c.curve_to(360, 190, 300, 215, 210, 212); c.curve_to(130, 215, 76, 200, 70, 150); _line_fill(c, K, 7)
    c.move_to(76, 130); c.curve_to(40, 90, 22, 70, 14, 40); c.curve_to(34, 50, 62, 80, 96, 112); _line_fill(c, K, 6)   # poonchh
    c.arc(348, 105, 64, 0, 6.3); _line_fill(c, K, 7)                                                     # sir
    c.move_to(385, 95); c.curve_to(430, 98, 438, 140, 392, 146); c.curve_to(368, 140, 366, 108, 385, 95); _line_fill(c, K, 7)   # thuthni
    c.arc(424, 108, 9, 0, 6.3); c.set_source_rgb(0.02, 0.02, 0.03); c.fill()
    c.move_to(318, 66); c.curve_to(300, 20, 340, 6, 358, 52); c.curve_to(345, 66, 330, 70, 318, 66); _line_fill(c, (0.16, 0.12, 0.15), 6)   # kaan
    c.arc(374, 92, 11, 0, 6.3); c.set_source_rgb(1, 0.95, 0.85); c.fill(); c.arc(377, 92, 6, 0, 6.3); c.set_source_rgb(0.8, 0.1, 0.05); c.fill()   # laal aankh
    c.move_to(392, 140); c.line_to(400, 166); c.line_to(410, 140); c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.set_source_rgb(0.1, 0.05, 0.06); c.set_line_width(3); c.stroke()  # daant
    for i in range(7):                                                                                     # laal phool ki mala
        x = 300 + i * 10; y = 150 + 14 * math.sin(i / 6 * math.pi)
        c.arc(x, y, 11, 0, 6.3); _line_fill(c, (0.85, 0.12, 0.12), 3)
    s.write_to_png(f"{OUT}/fx_dog.png")
fx_dog()

# ---------------- voices: same loudness, short pauses, mouth shapes from the sound ----------------
z = zipfile.ZipFile(os.environ["VOICE_ZIP"]); z.extractall(f"{B}/audio2")
words = json.load(open(f"{B}/audio2/words.json"))
FPS = 30; SR = 44100
def to_wav(k):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{B}/audio2/{k}.mp3", "-ar", str(SR), "-ac", "1", f"{OUT}/{k}.wav"], check=True)
    w = wave.open(f"{OUT}/{k}.wav"); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; w.close()
    ws = words[k]
    for i in range(1, len(ws)):   # shorten long pauses between words to 0.4 s
        gap = ws[i][1] - (ws[i - 1][1] + ws[i - 1][2])
        if gap > 0.55:
            cut = gap - 0.4; c0 = ws[i - 1][1] + ws[i - 1][2] + 0.18
            a = np.concatenate([a[:int(c0 * SR)], a[int((c0 + cut) * SR):]])
            for j in range(i, len(ws)): ws[j][1] -= cut
    st = max(0.0, ws[0][1] - 0.06)    # trim leading silence
    if st > 0.02:
        a = a[int(st * SR):]
        for j in range(len(ws)): ws[j][1] -= st
    end = ws[-1][1] + ws[-1][2] + 0.22; a = a[:int(end * SR)]
    a[-int(0.05 * SR):] *= np.linspace(1, 0, int(0.05 * SR))
    fr = a[:len(a) // 441 * 441].reshape(-1, 441); e = np.sqrt((fr ** 2).mean(1))   # same loudness for every voice
    voiced = fr[e > e.max() * 0.15]; rms = np.sqrt((voiced ** 2).mean()) if len(voiced) else 0.1
    a = a * min(0.17 / max(rms, 1e-4), 0.97 / max(np.abs(a).max(), 1e-4))
    w = wave.open(f"{OUT}/{k}.wav", "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    return a
O_V = set("ोौूुउऊओऔ"); E_V = set("ेैिीइईएऐ")
lip = {}
for k in words:
    a = to_wav(k); d = len(a) / SR; n = int(d * FPS) + 1; win = int(SR * 0.045)
    rr = []
    for f in range(n):
        cc = int(f / FPS * SR); seg = a[max(0, cc - win // 2): cc + win // 2]
        rr.append(float(np.sqrt(np.mean(seg ** 2))) if len(seg) > 64 else 0)
    ref = np.percentile(rr, 90) + 1e-9; rr = [r / ref for r in rr]
    sh = []
    for f in range(n):
        t = f / FPS; wd = next((w for w in words[k] if w[1] <= t < w[1] + w[2]), None)
        if wd is None or rr[f] < 0.12: sh.append("X"); continue
        txt = wd[0]; pos = (t - wd[1]) / max(wd[2], 1e-3)
        vow = [ch for ch in txt if ch in O_V or ch in E_V]
        v = vow[min(int(pos * len(vow)), len(vow) - 1)] if vow else None
        if rr[f] < 0.35: s_ = "M" if txt[:1] in "मबपभ" and pos < 0.2 else "A"
        elif v in O_V: s_ = "O"
        elif v in E_V: s_ = "E"
        elif rr[f] > 0.8: s_ = "B"
        else: s_ = "A"
        sh.append(s_)
    for f in range(1, len(sh) - 1):
        if sh[f - 1] == sh[f + 1] != sh[f]: sh[f] = sh[f - 1]
    lip[k] = {"shapes": sh, "dur": d, "words": words[k], "text": EPI["LINES"][k][0]}
json.dump(lip, open(f"{B}/proj/lip.json", "w"), ensure_ascii=False)

# ---------------- sounds ----------------
for src, dst in (("shimmers/shimmer-short-sparkle", "sfx_spark"), ("shimmers/shimmer-medium-bright", "sfx_shimmer"),
                 ("cinematic-hits/cinematic-drum-big", "sfx_drum"), ("whooshes/whoosh-medium-medium", "sfx_whoosh"),
                 ("appear-and-vanish/appear-materialise", "sfx_appear"), ("whooshes/whoosh-slow-soft", "sfx_whoosh_soft"),
                 ("whooshes/whoosh-fast-hard", "sfx_swish"), ("impacts/impact-heavy-hard", "sfx_impact"),
                 ("cinematic-hits/cinematic-thunder-big", "sfx_thunder"), ("whooshes/whoosh-slow-hard", "sfx_whoosh_big")):
    f_ = os.path.join(REPO, "sfx", src + ".wav")
    if os.path.exists(f_): shutil.copy(f_, f"{OUT}/{dst}.wav")
    else:   # a missing sound must never stop the video: use a quiet stand-in
        print("awaaz nahi mili, chup wali laga rahe hain:", src); shutil.copy(os.path.join(REPO, "sfx", "whooshes/whoosh-slow-soft.wav"), f"{OUT}/{dst}.wav")
def save(name, x):
    x = np.clip(x, -1, 1); w = wave.open(f"{OUT}/{name}.wav", "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()
def lowpass(x, a):
    y = np.zeros_like(x); acc = 0.0
    for i in range(len(x)): acc += a * (x[i] - acc); y[i] = acc
    return y
rng = np.random.default_rng(3)
t = np.arange(int(SR * 60)) / SR    # morning forest: breeze + birds
amb = lowpass(rng.standard_normal(len(t)), 0.012) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t)) * 0.45
for k in range(70):
    t0 = rng.uniform(0, 59); f0 = rng.uniform(2600, 4200); i0 = int(t0 * SR)
    for j in range(rng.integers(2, 5)):
        tt = np.arange(int(0.07 * SR)) / SR; st = i0 + int(j * 0.11 * SR)
        if st + len(tt) < len(amb):
            amb[st:st + len(tt)] += np.sin(2 * np.pi * (f0 + 900 * tt / 0.07) * tt) * np.sin(np.pi * tt / 0.07) * 0.05
save("sfx_morning", amb)
dark = lowpass(rng.standard_normal(len(t)), 0.004) * 0.9 + np.sin(2 * np.pi * 55 * t) * 0.05   # dark forest drone
for k in range(10):
    i0 = int(rng.uniform(1, 57) * SR); tt = np.arange(int(0.5 * SR)) / SR
    dark[i0:i0 + len(tt)] += np.sin(2 * np.pi * 420 * tt) * np.exp(-tt * 6) * 0.08   # owl-like hoot
save("sfx_dark", dark)
pad = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((220, 0.08), (330, 0.06), (440, 0.04), (660, 0.02))) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.3 * t))
save("sfx_pad", pad)
tt = np.arange(int(SR * 0.08)) / SR
save("sfx_click", (rng.standard_normal(len(tt)) * np.exp(-tt * 90) * 0.7 + np.sin(2 * np.pi * 1600 * tt) * np.exp(-tt * 70) * 0.4))
tt = np.arange(int(SR * 1.4)) / SR
save("sfx_ting", sum((np.sin(2 * np.pi * 2093 * (tt - d)) + 0.5 * np.sin(2 * np.pi * 4186 * (tt - d))) * np.exp(-(tt - d) * 4) * (tt > d) for d in (0, 0.28)) * 0.25)
print("ok", {k: round(v["dur"], 2) for k, v in lip.items()})
