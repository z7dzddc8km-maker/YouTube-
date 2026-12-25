"""More locations, each with a foreground, a middle and a far layer so shots have depth.
Every place is (still boxes, moving(boxes, t))."""
import math, random
import numpy as np
from kit import *

def _floor(L, colour, stripe=None, zone=(-4, 2), seed=4, step=1.0):
    r = random.Random(seed)
    box(L, I, (0, -1, -20), (90, 2, 70), colour, fl=0)
    for x in range(-9, 10):
        for z in range(-12, 12):
            c = stripe if stripe and zone[0] < z < zone[1] else colour
            d = r.uniform(-7, 7)
            box(L, I, (x + .5, -.06, z + .5), (step, .14, step), (c[0] + d, c[1] + d, c[2] + d), fl=0)

def _tower(L, x, z, w, h, colour, r, lit=.45):
    box(L, I, (x, h / 2, z), (w, h, 1.4), colour)
    box(L, I, (x, h + .12, z), (w + .2, .24, 1.6), (colour[0] * .6, colour[1] * .6, colour[2] * .6))
    y = .9
    while y < h - .5:
        wx = -w / 2 + .35
        while wx < w / 2 - .2:
            on = r.random() < lit
            box(L, I, (x + wx, y, z + .72), (.28, .42, .04), (255, 222, 120) if on else (84, 66, 96), e=1 if on else 0, fl=0)
            wx += .55
        y += .8

def _tree(L, x, z, s=1.0):
    box(L, I, (x, .7 * s, z), (.3 * s, 1.4 * s, .3 * s), (122, 66, 34))
    for dx, dy, w, c in [(0, 1.8, 1.3, (80, 140, 40)), (-.4, 1.55, .9, (66, 120, 34)), (.45, 1.6, .85, (104, 160, 46)), (0, 2.5, .8, (120, 172, 50))]:
        box(L, I, (x + dx * s, dy * s, z), (w * s, w * .8 * s, w * s), c, r=(0, .4, 0))

def _flowers(L, n, seed, xr=(-5, 5), zr=(3, 7)):
    r = random.Random(seed)
    for _ in range(n):
        x, z = r.uniform(*xr), r.uniform(*zr)
        if abs(x) < .9:
            continue
        box(L, I, (x, .14, z), (.04, .24, .04), (62, 114, 36), fl=0)
        box(L, I, (x, .3, z), (.13, .09, .13), r.choice([(255, 212, 48), (255, 255, 255), (240, 84, 96), (200, 100, 245)]), fl=0)

def city():
    L, r = [], random.Random(11)
    _floor(L, (128, 112, 118), (74, 64, 78), (-5, -1))
    for x in range(-8, 9, 2):
        box(L, I, (x, .03, -3), (.9, .03, .14), (255, 210, 63), fl=0)
    for k in range(-4, 5):
        box(L, I, (k * .5, .035, -2.9), (.28, .03, 3.6), (250, 240, 224), fl=0)
    for x in range(-22, 23, 4):                               # far skyline
        _tower(L, x + r.uniform(-1, 1), -30, r.uniform(2.2, 3.2), r.uniform(9, 18), (150, 96, 122), r, .25)
    for x in range(-12, 13, 3):                               # middle
        _tower(L, x + r.uniform(-.4, .4), -15, r.uniform(1.8, 2.4), r.uniform(5, 10), r.choice([(96, 126, 150), (176, 90, 82), (128, 80, 128)]), r)
    for x, c in [(-5.2, (214, 150, 92)), (-2.0, (190, 96, 74)), (2.4, (84, 140, 128)), (5.6, (214, 120, 70))]:
        box(L, I, (x, 1.3, -7.4), (2.8, 2.6, 1.6), c)         # shop fronts
        box(L, I, (x, 1.0, -6.56), (2.0, 1.4, .06), (255, 214, 130), e=1)
        for k in range(6):
            box(L, I, (x - 1.15 + k * .46, 2.0, -6.3), (.46, .2, .7), (232, 70, 60) if k % 2 else (255, 244, 226), r=(.3, 0, 0))
    for x in (-3.5, 3.5):
        box(L, I, (x, 1.7, -5.4), (.14, 3.4, .14), (56, 42, 56))
        box(L, I, (x, 3.5, -5.4), (.36, .9, .3), (44, 34, 46))
        for y, c in [(3.77, (255, 70, 60)), (3.5, (120, 90, 40)), (3.23, (70, 110, 70))]:
            box(L, I, (x, y, -5.23), (.18, .18, .04), c, e=1)
    _tree(L, -3.6, .2); _tree(L, 3.8, -.6, 1.1)
    for x, z in [(-2.0, 3.6), (2.1, 4.2)]:                    # foreground: hydrant and bin
        box(L, I, (x, .35, z), (.36, .7, .36), (220, 62, 50) if x < 0 else (70, 120, 96))
        box(L, I, (x, .76, z), (.46, .14, .46), (250, 210, 70) if x < 0 else (50, 90, 74))
    def moving(M_, t):
        for i, (c, lane, speed) in enumerate([((232, 70, 60), -2.0, 3.2), ((255, 200, 40), -4.1, -2.6), ((58, 120, 214), -2.0, 3.2)]):
            x = ((t * speed + i * 7.3) % 22) - 11
            box(M_, I, (x, .55, lane), (2.0, .55, 1.0), c)
            box(M_, I, (x - .1, 1.05, lane), (1.1, .5, .92), c)
            box(M_, I, (x - .1, 1.08, lane + .48), (.9, .32, .02), (170, 220, 250), e=1)
            for dx in (-.65, .65):
                box(M_, I, (x + dx, .25, lane + .45), (.45, .45, .18), (30, 26, 34), r=(0, 0, t * speed * 2))
    return L, moving

def office():
    L, r = [], random.Random(13)
    _floor(L, (150, 112, 92))
    box(L, I, (0, .35, -9), (18, .7, .3), (108, 76, 108))     # low wall under a big window
    for x in range(-9, 10, 3):
        box(L, I, (x, 4, -9), (.18, 8, .3), (108, 76, 108))
    for x in range(-16, 17, 3):
        _tower(L, x + r.uniform(-.6, .6), -24, r.uniform(1.8, 2.6), r.uniform(5, 12), (150, 96, 122), r, .3)
    for x, z in [(-2.9, -3.2), (2.9, -3.2), (-2.6, -6), (.2, -6.4), (2.8, -6)]:
        box(L, I, (x, 1.05, z), (2.0, .12, 1.0), (206, 140, 84))
        for dx in (-.85, .85):
            box(L, I, (x + dx, .5, z), (.12, 1.0, .8), (90, 66, 70))
        box(L, I, (x, 1.7, z - .2), (1.0, .7, .1), (40, 32, 44))
        box(L, I, (x, 1.7, z - .14), (.86, .56, .02), (150, 226, 255), e=1)
        box(L, I, (x, 1.22, z - .2), (.12, .26, .12), (40, 32, 44))
        box(L, I, (x + .7, 1.24, z + .2), (.18, .24, .18), (232, 70, 60))
    for x, z in [(-2.2, 2.8), (2.4, 3.4)]:                    # plants up front
        box(L, I, (x, .3, z), (.55, .6, .55), (186, 100, 66))
        for k in range(14):
            box(L, I, (x + r.uniform(-.35, .35), .75 + r.uniform(0, .8), z + r.uniform(-.3, .3)), (.3, .16, .2), (70 + k * 4, 134 + k * 3, 44), r=(0, r.uniform(0, 3), r.uniform(-.6, .6)))
    return L, None

def shop():
    L, r = [], random.Random(14)
    _floor(L, (214, 188, 160), (192, 160, 136), (-2, 4))
    box(L, I, (0, 4, -10), (18, 8, .4), (96, 150, 140))
    for x, z in [(-3.2, -2), (-3.2, -5), (3.2, -2), (3.2, -5), (0, -8.6)]:
        for y in (.3, 1.1, 1.9, 2.7):
            box(L, I, (x, y, z), (2.4, .1, .9), (130, 86, 60))
            k = -1.0
            while k < 1.1:
                h = r.uniform(.3, .6)
                box(L, I, (x + k, y + h / 2 + .05, z + .1), (.3, h, .4), r.choice([(232, 70, 60), (255, 200, 40), (58, 120, 214), (90, 170, 70), (200, 100, 220), (250, 240, 224)]))
                k += .38
        for dx in (-1.2, 1.2):
            box(L, I, (x + dx, 1.5, z), (.1, 3.0, .9), (100, 66, 48))
    for x, c in [(-2.0, (232, 70, 60)), (2.0, (255, 160, 40))]:   # fruit crates in front
        box(L, I, (x, .3, 3.3), (1.0, .6, .8), (160, 104, 60))
        for k in range(12):
            box(L, I, (x - .33 + (k % 4) * .22, .7, 3.05 + (k // 4) * .22), (.2, .2, .2), c)
    for x in (-3, 0, 3):
        box(L, I, (x, 6.2, -4), (1.6, .14, .5), (255, 246, 214), e=1, fl=0)
    return L, None

def beach():
    L, r = [], random.Random(15)
    box(L, I, (0, -1, -4), (90, 2, 26), (232, 182, 116), fl=0)
    for _ in range(160):
        box(L, I, (r.uniform(-8, 8), .02, r.uniform(-8, 9)), (r.uniform(.1, .4), .03, r.uniform(.1, .3)), (216, 160, 100), fl=0)
    box(L, I, (0, -1.05, -40), (90, 2, 48), (40, 134, 160), fl=0)
    for x, z, s in [(-14, -45, 5), (15, -50, 6)]:
        for i in range(5):
            box(L, I, (x, i * .9, z), (s * (2 - i * .34), .9, s), (96, 120, 70) if i else (190, 150, 100), fl=0)
    for x, z, h in [(-3.6, -3, 4.2), (3.9, -5, 5.0), (-5.5, -8, 4.5)]:   # palms
        for i in range(8):
            box(L, I, (x + i * i * .012 * (1 if x < 0 else -1), i * h / 8 + .3, z), (.34 - i * .015, h / 8 + .05, .34 - i * .015), (140, 92, 54))
        tx = x + .7 * (1 if x < 0 else -1)
        for a in range(6):
            an = a * 1.05
            box(L, I, (tx + math.cos(an) * .9, h + .25, z + math.sin(an) * .9), (1.8, .12, .5), (74, 140, 52), r=(0, -an, -.28))
        box(L, I, (tx, h + .2, z), (.4, .4, .4), (120, 74, 40))
    box(L, I, (2.6, 1.0, -.6), (.1, 2.0, .1), (250, 240, 224))
    for i, w in enumerate([2.0, 1.5, .9, .3]):
        box(L, I, (2.6, 2.0 + i * .14, -.6), (w, .15, w), (232, 70, 60) if i % 2 == 0 else (250, 240, 224), r=(0, .7, 0))
    box(L, I, (-2.1, .04, 2.6), (1.4, .05, 2.2), (58, 120, 214), r=(0, .3, 0), fl=0)
    for x, z in [(2.0, 3.8), (-1.6, 4.6), (2.7, 1.8)]:
        box(L, I, (x, .1, z), (.34, .18, .3), (240, 120, 100), r=(0, x, 0))
    def moving(M_, t):
        for k in range(9):
            z = -16.4 - k * 3.2 + math.sin(t * 1.4 + k) * .5
            for x in range(-24, 25, 6):
                box(M_, I, (x + (k % 3) * 2 + math.sin(t * .6 + k) * 1.2, .02, z), (2.4, .06, .22), (255, 236, 220), e=1, fl=0)
        bx = ((t * .5 + 6) % 30) - 15
        box(M_, I, (bx, .5, -26), (2.4, .6, 1), (150, 60, 50), fl=0)
        box(M_, I, (bx, 1.9, -26), (.1, 2.4, .1), (90, 60, 40), fl=0)
        box(M_, I, (bx + .6, 2.0, -26), (1.1, 1.7, .06), (255, 244, 226), fl=0)
    return L, moving

def desert():
    L, r = [], random.Random(16)
    _floor(L, (222, 142, 78), (204, 122, 66))
    for x, z, w, h in [(-10, -20, 14, 2.4), (11, -26, 16, 3.4), (0, -36, 22, 4.5)]:    # dunes
        for i in range(6):
            box(L, I, (x, h * i / 6, z), (w * (1 - i * .15), h / 6 + .05, 5), (226 - i * 4, 146 - i * 3, 82), fl=0)
    for x, z, s in [(-8, -30, 1.4), (8.5, -18, 1.0)]:          # rock arches
        for dx in (-1.6, 1.6):
            for i in range(6):
                box(L, I, (x + dx * s, (i + .5) * s, z), (1.2 * s, s * 1.02, 1.2 * s), (170 + r.uniform(-10, 10), 86, 62))
        box(L, I, (x, 6.4 * s, z), (5 * s, s, 1.3 * s), (186, 96, 66))
    for x, z, h in [(-3.3, -2, 2.6), (3.1, -5, 3.2), (-5, -9, 2.2), (2.6, 2.8, 1.1)]:
        box(L, I, (x, h / 2, z), (.45, h, .45), (84, 140, 66))
        for side, y in [(-1, h * .55), (1, h * .4)]:
            box(L, I, (x + side * .4, y, z), (.45, .28, .28), (84, 140, 66))
            box(L, I, (x + side * .65, y + h * .18, z), (.28, h * .4, .28), (100, 158, 72))
    for _ in range(40):
        x, z, s = r.uniform(-6, 6), r.uniform(-8, 7), r.uniform(.1, .4)
        if abs(x) > 1.4:
            box(L, I, (x, s * .3, z), (s, s * .6, s), (164, 92, 66), r=(0, x, 0))
    return L, None

def snow():
    L, r = [], random.Random(17)
    _floor(L, (212, 202, 224), (192, 184, 212))
    for x, z, h, w in [(-11, -40, 13, 16), (7, -46, 17, 20), (20, -38, 10, 14)]:
        for i in range(12):
            f = i / 12
            box(L, I, (x, h * (i + .5) / 12, z), (w * (1 - f * .92), h / 12 * 1.03, w * (1 - f * .92) * .6), (255, 236, 232) if f > .5 else (140, 110, 150), r=(0, .35, 0), fl=0)
    for _ in range(26):
        x, z = r.uniform(-9, 9), r.uniform(-18, -5)
        s = r.uniform(.8, 1.4)
        box(L, I, (x, .5 * s, z), (.3 * s, s, .3 * s), (108, 66, 44))
        for i, w in enumerate([1.7, 1.3, .9, .45]):
            box(L, I, (x, (1.1 + i * .55) * s, z), (w * s, .42 * s, w * s), (44, 100, 84), r=(0, .5, 0))
            box(L, I, (x, (1.36 + i * .55) * s, z), (w * s * .85, .12 * s, w * s * .85), (250, 244, 255), r=(0, .5, 0))
    for row in range(4):                                       # igloo
        n, rad = 10 - row * 2, 1.5 - row * row * .11
        for k in range(n):
            a = k / n * 6.283 + row * .3
            box(L, I, (-3.4 + math.cos(a) * rad, .25 + row * .45, -3.4 + math.sin(a) * rad), (.9 - row * .08, .46, .5), (226, 236, 255), r=(0, -a + 1.57, 0))
    box(L, I, (-3.4, .4, -1.8), (.7, .8, .5), (60, 50, 80))
    for x, z in [(2.3, 3.4), (-2.2, 4.2)]:                     # snowballs in front
        box(L, I, (x, .3, z), (.7, .6, .6), (250, 246, 255), r=(0, .5, 0))
    def moving(M_, t):
        g = random.Random(18)
        for _ in range(150):
            x, z, sp = g.uniform(-7, 7), g.uniform(-9, 8), g.uniform(.6, 1.3)
            y = 8 - ((t * sp + g.random() * 8) % 8)
            box(M_, I, (x + math.sin(t + z) * .25, y, z), (.05, .05, .05), (255, 255, 255), e=1, fl=0)
    return L, moving

def park():
    L, r = [], random.Random(19)
    _floor(L, (108, 146, 48), (196, 140, 92), (-1, 2))
    for x in range(-20, 21, 4):
        _tower(L, x + r.uniform(-1, 1), -34, r.uniform(2, 3), r.uniform(6, 12), (150, 96, 122), r, .2)
    for _ in range(22):
        x, z = r.uniform(-11, 11), r.uniform(-20, -7)
        _tree(L, x, z, r.uniform(1.0, 1.5))
    box(L, I, (2.6, .03, -4.2), (3.6, .05, 2.4), (96, 160, 190), fl=0)
    box(L, I, (-2.8, .6, -2.6), (1.8, .12, .6), (170, 104, 58))
    box(L, I, (-2.8, 1.05, -2.9), (1.8, .5, .1), (170, 104, 58))
    for dx in (-.75, .75):
        box(L, I, (-2.8 + dx, .3, -2.6), (.12, .6, .5), (56, 42, 56))
    box(L, I, (3.0, 1.5, -.8), (.14, 3.0, .14), (56, 42, 56))
    box(L, I, (3.0, 3.1, -.8), (.4, .34, .4), (255, 226, 130), e=1)
    _flowers(L, 90, 20)
    def moving(M_, t):
        for k in range(5):
            box(M_, I, (2.6 + math.sin(t * .7 + k * 2) * 1.3, .08, -4.2 + math.cos(t * .5 + k) * .8), (.3, .05, .05), (255, 244, 230), e=1, fl=0)
    return L, moving

def kitchen():
    L = []
    for x in range(-8, 9):
        for z in range(-5, 10):
            box(L, I, (x, -.06, z), (1, .14, 1), (236, 214, 190) if (x + z) % 2 else (196, 104, 78), fl=0)
    box(L, I, (0, 5, -5.3), (18, 10, .3), (232, 180, 108), fl=0)
    for x in range(-6, 7):
        box(L, I, (x * 1.0, .8, -4.5), (.98, 1.6, 1.1), (70, 130, 128))
        box(L, I, (x * 1.0 + .25, 1.0, -3.93), (.08, .4, .05), (250, 240, 224))
    box(L, I, (0, 1.66, -4.45), (13.2, .14, 1.25), (240, 226, 208))
    for x in (-3.4, -2.2, 2.2, 3.4):
        box(L, I, (x, 3.9, -4.9), (1.15, 1.3, .6), (70, 130, 128))
    box(L, I, (0, 3.6, -5.1), (2.2, 1.9, .1), (250, 232, 208))
    box(L, I, (0, 3.6, -5.04), (1.9, 1.6, .06), (255, 170, 110), e=1)
    disc(L, I, (.45, 4.0, -4.98), .26, (255, 236, 120))
    box(L, I, (-2.6, 2.05, -4.3), (.8, .6, .8), (190, 60, 50))
    box(L, I, (2.8, 2.6, -4.4), (1.1, 1.8, .9), (236, 240, 246))
    box(L, I, (2.4, .9, 2.4), (1.6, .14, 1.0), (170, 104, 58))
    for dx in (-.7, .7):
        box(L, I, (2.4 + dx, .45, 2.4), (.12, .9, .8), (120, 74, 40))
    for k, c in enumerate([(232, 70, 60), (255, 200, 40), (90, 170, 70), (232, 70, 60)]):
        box(L, I, (2.0 + k * .28, 1.12, 2.4), (.24, .26, .24), c)
    return L, None

PLACES = {f.__name__: f for f in (city, office, shop, beach, desert, snow, park, kitchen)}
