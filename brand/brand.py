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

SKIN, HAIR, FUR, SPOT = "c8865a", "3a2416", "e39a35", "5a3418"
LOOK = dict(shirt=SKIN, pants=FUR, skin=SKIN, hair=HAIR, shoes=SKIN)
T = .2   # pose time (eyes open)


def caveman(o, x, z):
    world.person(o, x, z, 0, T, "happy", LOOK, "wave")
    # swap the dotted smile for one solid grin
    dotted = world.rgb("3a1410")
    o[:] = [b for b in o if not np.allclose(b[15:18], dotted)]
    n = world.Node(o, (x, 0, z))
    # fur tunic over one shoulder, belt and spots
    n.box((0, 1.21, 0), (.9, .7, .5), FUR, r=.09, pat=3)
    n.box((-.24, 1.68, 0), (.3, .42, .5), FUR, r=.08, roll=-.25)
    n.box((0, .9, 0), (.92, .13, .52), SPOT, r=.04)
    for sx, sy, d in ((-.27, 1.38, .15), (.2, 1.18, .19), (-.1, 1.05, .1), (.3, 1.45, .11), (-.25, 1.73, .1)):
        n.ball((sx, sy, .255), (d, d * .8, .03), SPOT)
    # beard: one smooth shape, mouth left clear
    n.ball((0, 1.8, .27), (.9, .42, .36), HAIR)
    for k in (-1, 1):
        n.ball((k * .36, 2.0, .28), (.17, .5, .22), HAIR, roll=-k * .12)
    for i in range(-30, 31):   # one smooth smile line
        u = i / 30
        n.ball((u * .15, 1.99 + .07 * u * u, .365), (.04, .04, .03), "3a1410", glow=.7)
    n.ball((0, 2.165, .42), (.17, .13, .12), "b8724a")   # nose
    # wooden club
    n.box((-.72, 1.2, .24), (.15, .6, .15), "7a4a25", r=.07, roll=.42)
    n.ball((-.95, 1.7, .24), (.38, .78, .38), "7a4a25", roll=.42)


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


def shoot(w, h, eye, target, fov):
    o = scenery()
    first = len(o)
    caveman(o, 0, 0)
    for box in o[first:]:
        box[-1] = 0   # switch off the cloth pattern
    sky_top, sky_low = world.rgb("3b2a78"), world.rgb("ff9a5c")
    cam = (*eye, *target, math.radians(fov), *sky_top, *sky_low, .36, .006, .55)
    data = struct.pack("i16f", len(o), *cam) + np.asarray(o, np.float32).tobytes()
    raw = subprocess.run([os.path.join(ROOT, "render"), str(w * 2), str(h * 2)], input=data, capture_output=True, check=True).stdout
    img = cv2.resize(np.frombuffer(raw, np.uint8).reshape(h * 2, w * 2, 3), (w, h), interpolation=cv2.INTER_AREA)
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
banner = shoot(2560, 1440, (-1.45, 2.05, 11.5), (-1.45, 1.9, 0), 34)
words(banner, [("ANCIENT BRAIN", 112, "white"), ("MODERN LIFE", 112, "#ffd23f")], 900, 610)
banner.save(os.path.join(ROOT, "docs", "brand", "banner.png"))
shoot(800, 800, (.45, 2.35, 4.2), (0, 2.12, 0), 27).save(os.path.join(ROOT, "docs", "brand", "profile.png"))
