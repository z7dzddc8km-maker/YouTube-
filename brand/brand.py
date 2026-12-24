"""Caveman channel art, rendered with the same engine as the videos.
Run from the repo root:  python3 brand/brand.py
Makes docs/brand/banner.png (2560x1440) and docs/brand/profile.png (800x800)."""
import math, os, random, struct, subprocess, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import world

T = .2   # pose time (eyes open)


def scenery():
    o, rnd = [], random.Random(4)
    n = world.Node(o)
    n.box((0, -.5, 0), (90, 1, 90), "8f5a32", r=0)
    for _ in range(60):   # pebbles and grass
        n.ball((rnd.uniform(-9, 9), .04, rnd.uniform(-4, 4)), (.22, .14, .22), rnd.choice(["8a6a4a", "c9a15a", "7f8f3a"]))
    # cave
    for x, y, d in ((-6.6, .8, 3.4), (-5.6, 2.5, 2.8), (-4.0, 3.1, 2.6), (-2.7, 2.0, 2.4), (-2.3, .5, 2.2), (-7.9, .2, 2.6)):
        n.ball((x, y, -5.5), (d, d * .85, 2.0), rnd.choice(["6e5a52", "7d675c", "65534c"]))
    n.box((-4.4, .9, -4.75), (1.9, 2.1, .4), "160e0c", r=.8, glow=.9)
    for x, h in ((3.6, 2.2), (6.2, 3.4), (8.8, 2.6), (11, 4)):   # mesas
        n.box((x, h / 2, -11), (2.4, h, 2), "8f4a3c", r=.3)
        n.box((x, h + .2, -11), (2.0, .5, 1.7), "a85a44", r=.2)
    for x, z in ((5.4, -5.0), (8.0, -7.0), (-9.5, -8.0)):
        world._tree(n, x, z, rnd, ["5d8a35", "6f9c3c"])
    n.ball((2.6, 3.0, -16), (3.0, 3.0, .3), "ffd45a", glow=1.35)   # setting sun
    # campfire
    for k in range(6):
        a = k * math.tau / 6
        n.ball((1.75 + .38 * math.cos(a), .08, .1 + .38 * math.sin(a)), (.24, .18, .24), "6b6560")
    for roll in (-1.25, 1.25):
        n.box((1.75, .14, .1), (.14, .8, .14), "5a3418", r=.06, roll=roll)
    for y, d, c in ((.34, .42, "ff5a1f"), (.6, .3, "ff9a1f"), (.84, .18, "ffe04a")):
        n.ball((1.75, y, .1), (d, d * 1.3, d), c, glow=1.3)
    return o


def shrink(parts, k, at):
    for part in parts:
        for i in range(3):
            part[i] = part[i] * k + at[i]
            part[i + 3] *= k
        if part[19] > 0:
            part[19] *= k


def lush(o):
    """Extra greenery and wildlife for the wide banner."""
    n, rnd = world.Node(o), random.Random(12)
    greens = ["3f8f3a", "55a83f", "6fbb45", "2f7a3c"]
    # grassy ground with a dirt clearing for Grug
    n.box((0, .006, -1), (60, .012, 30), "5f8f36", r=0)
    n.ball((.3, .012, .4), (7.5, .03, 3.8), "9a6a38")
    # jungle line along the back, and taller trees at the sides
    for i in range(34):
        x = -17 + i * 1.05 + rnd.uniform(-.3, .3)
        d = rnd.uniform(1.3, 2.5)
        n.ball((x, d * .25, -10 - rnd.uniform(0, 1.5)), (d, d * .9, d), rnd.choice(greens))
    for x, z in ((-12, -7), (-8.8, -4.5), (-6.8, -9), (-1.2, -9), (1.0, -8), (4.2, -7.5), (6.6, -3.5), (10, -5)):
        world._tree(n, x, z, rnd, greens)
    # bushes, ferns, grass tufts and flowers
    for x, z, d in ((-7.6, -2.8, 1.3), (-6.6, -3.6, 1.0), (-2.0, -3.6, 1.1), (-1.0, -3.9, .8), (3.3, -3.2, 1.0),
                    (4.5, -2.4, 1.3), (-8.0, .8, 1.2), (5.4, .6, 1.1), (-4.9, -3.9, .7)):
        for dx, dd in ((0, 1), (-.45, .7), (.48, .75)):
            n.ball((x + dx * d, d * dd * .3, z + rnd.uniform(-.2, .2)), (d * dd, d * dd * .75, d * dd), rnd.choice(greens))
    for _ in range(170):
        x, z = rnd.uniform(-10, 7), rnd.uniform(-4.5, 4.5)
        if (x - .3) ** 2 / 14 + (z - .4) ** 2 / 3.6 < 1:
            continue
        for k in (-1, 0, 1):
            n.ball((x + k * .07, .13, z), (.07, .34 - .07 * abs(k), .07), rnd.choice(greens), roll=-k * .4)
        if rnd.random() < .28:
            n.ball((x + .16, .2, z + .1), (.15, .15, .15), rnd.choice(["ff5d73", "ffd23f", "ffffff", "c46bff"]), glow=.95)
    # a friendly baby mammoth
    fur, ivory = "8a4f2c", "fff0cf"
    first = len(o)
    m = world.Node(o, (0, 0, 0), world.rot(-.5))
    for x in (-.55, .55):
        for z in (-.5, .5):
            m.box((x, .4, z), (.42, .8, .42), fur, r=.18)
    m.ball((0, 1.3, 0), (2.1, 1.5, 1.7), fur)
    m.ball((.85, 1.75, .25), (1.2, 1.25, 1.15), fur)
    for k in (-1, 1):
        m.ball((.75, 1.8, .25 + k * .62), (.55, .75, .18), "a5653a")
        m.ball((1.35, 1.9, .25 + k * .26), (.14, .18, .14), "17110e", glow=.6)
        for i in (j / 5 for j in range(31)):
            m.ball((1.35 + .12 * i, 1.3 - .09 * i + .022 * i * i, .25 + k * .34), (.17, .17, .17), ivory)
    for i in (j / 5 for j in range(36)):
        d = .42 - .03 * i
        m.ball((1.45 + .07 * i, 1.55 - .17 * i, .25), (d, d, d), fur)
    shrink(o[first:], .6, (-6.3, 0, 0))   # baby size, left of the title
    # birds in the sky
    for x, y in ((-6.6, 4.3), (-5.7, 4.7), (-4.9, 4.2), (3.0, 4.5), (3.8, 4.1)):
        for k in (-1, 1):
            n.box((x + k * .16, y, -3), (.36, .06, .08), "2b1c33", r=.03, roll=k * .45)


def portrait_extras(o):
    """Leaves, flowers and birds that sit close around Grug in the round profile photo."""
    n, rnd = world.Node(o), random.Random(8)
    greens = ["3f8f3a", "55a83f", "6fbb45", "2f7a3c"]
    for side in (-1, 1):
        for _ in range(22):
            x, y = side * rnd.uniform(1.05, 2.3), rnd.uniform(.5, 1.95)
            d = rnd.uniform(.35, .7)
            n.ball((x, y, rnd.uniform(-2.2, -1.3)), (d, d * .8, d), rnd.choice(greens))
        for x, y, c in ((.95, 1.75, "ff5d73"), (1.25, 1.45, "ffd23f"), (1.05, 1.2, "c46bff")):
            n.ball((side * x, y, -.9), (.13, .13, .08), c)
            n.ball((side * x, y, -.85), (.05, .05, .03), "fff4c8")
    for x, y in ((-1.05, 3.05), (-.75, 3.3), (1.0, 3.2)):
        for k in (-1, 1):
            n.box((x + k * .07, y, -2), (.17, .03, .04), "2b1c33", r=.015, roll=k * .45)


def shoot(w, h, eye, target, fov, extra=False, portrait=False, shift=0):
    o = scenery()
    if extra:
        lush(o)
    if portrait:
        portrait_extras(o)
    first = len(o)
    world.person(o, 0, 0, 0, T, "happy", world.CAVEMAN, "wave")
    if extra:
        shrink(o[first:], .65, (0, 0, 0))
    sky_top, sky_low = world.rgb("3b2a78"), world.rgb("ff9a5c")
    tall = h + 2 * shift
    lens = 2 * math.atan(math.tan(math.radians(fov) / 2) * tall / h)
    cam = (*eye, *target, lens, *sky_top, *sky_low, .36, .006, .55)
    data = struct.pack("i16f", len(o), *cam) + np.asarray(o, np.float32).tobytes()
    raw = subprocess.run([os.path.join(ROOT, "render"), str(w * 2), str(tall * 2)], input=data, capture_output=True, check=True).stdout
    img = cv2.resize(np.frombuffer(raw, np.uint8).reshape(tall * 2, w * 2, 3)[shift * 4:], (w, h), interpolation=cv2.INTER_AREA)
    small = cv2.resize(img, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    lum = small.max(axis=2).astype(np.int16)
    small = (small * np.clip((lum - 222) / 33, 0, 1)[..., None]).astype(np.uint8)
    bloom = cv2.GaussianBlur(small, (0, 0), w / 220)
    return Image.fromarray(cv2.add(img, cv2.resize(bloom, (w, h))))


def words(im, lines, cx, y):
    d = ImageDraw.Draw(im)
    for text, size, colour in lines:
        font = ImageFont.truetype(os.path.join(ROOT, "fonts", "Poppins-Bold.ttf"), size)
        d.text((cx, y), text, font=font, fill=colour, anchor="ma", stroke_width=size // 9, stroke_fill="black")
        y += int(size * 1.15)


subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-fopenmp", "render.c", "-o", "render", "-lm"], cwd=ROOT, check=True)
# Banner: everything important sits inside the middle 1546x423 (what phones show).
# The camera looks left of the caveman so he stands right of the words.
banner = shoot(2560, 1440, (-1.45, 2.05, 11.5), (-1.45, 1.9, 0), 34, extra=True, shift=198)
words(banner, [("ANCIENT BRAIN", 112, "white"), ("MODERN LIFE", 112, "#ffd23f")], 990, 600)
banner.save(os.path.join(ROOT, "docs", "brand", "banner.png"))
shoot(800, 800, (.45, 2.35, 4.2), (0, 2.12, 0), 27, extra=True, portrait=True).save(os.path.join(ROOT, "docs", "brand", "profile.png"))
