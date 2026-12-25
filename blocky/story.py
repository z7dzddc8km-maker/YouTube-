"""Draws any story from the video maker in the channel's blocky style."""
import math, random
import cv2
import numpy as np
from kit import *
from places import PLACES

MOVING = {}

WALLS = {}


def _valley():
    L = []
    for dx, dy in [(-.9, -.3), (-.55, -.35), (.95, .15)]:
        stick(L, dx, dy, RED, 1.1)
    for dx, dy, w, h in [(.1, .25, .85, .45), (.55, .42, .34, .34), (.76, .18, .09, .45), (-.2, -.1, .11, .3), (.3, -.1, .11, .3), (.8, -.04, .22, .08)]:
        paint(L, dx - .15, dy, w, h, DK)
    return np.vstack([STA, np.array(L, np.float32)])


def _ground(L, colour, path):
    r = random.Random(4)
    box(L, I, (0, -1, -20), (90, 2, 70), colour, fl=0)
    for x in range(-9, 10):
        for z in range(-12, 9):
            c = path if -4 < z < 2 else colour
            d = r.uniform(-8, 8)
            box(L, I, (x + .5, -.06, z + .5), (1, .14, 1), (c[0] + d, c[1] + d, c[2] + d), fl=0)


def _street():
    L, r = [], random.Random(9)
    _ground(L, (112, 100, 108), (86, 76, 88))
    for x in range(-8, 9, 2):
        box(L, I, (x, .03, -1), (.9, .03, .16), (255, 210, 63), fl=0)
    for i, x in enumerate((-8.2, -5.2, -2.3, .7, 3.6, 6.6)):
        h = r.uniform(4, 8)
        c = [(190, 96, 74), (214, 150, 92), (150, 94, 128), (96, 126, 150)][i % 4]
        box(L, I, (x, h / 2, -9), (2.7, h, 2), c)
        box(L, I, (x, h + .12, -9), (2.9, .26, 2.2), (92, 56, 56))
        for wx in (-.75, 0, .75):
            y = 1.2
            while y < h - .6:
                lit = r.random() < .4
                box(L, I, (x + wx, y, -7.98), (.45, .6, .05), (255, 222, 120) if lit else (74, 60, 90), e=1 if lit else 0)
                y += 1.1
    for x in (-3.4, 3.4):
        box(L, I, (x, 1.6, -4.4), (.16, 3.2, .16), (60, 44, 56))
        box(L, I, (x, 3.3, -4.4), (.46, .34, .46), (255, 226, 130), e=1)
    return np.array(L, np.float32)


def _bedroom():
    L, r = [], random.Random(2)
    for x in range(-7, 8):
        for z in range(-5, 9):
            d = r.uniform(-7, 7)
            box(L, I, (x + .5, -.06, z), (1, .14, 1), (168 + d, 104 + d, 62 + d), fl=0)
    box(L, I, (0, 6, -5.2), (16, 12, .4), (150, 96, 130), fl=0)
    for x in np.arange(-7, 7.5, .9):
        box(L, I, (x, 6, -4.97), (.1, 12, .02), (168, 110, 140), fl=0)
    box(L, I, (1.3, 3.4, -4.9), (2.3, 2.2, .14), (250, 232, 208))
    box(L, I, (1.3, 3.4, -4.8), (2.0, 1.9, .06), (44, 40, 92), e=1)
    disc(L, I, (1.8, 3.9, -4.74), .28, (255, 244, 200))
    box(L, I, (1.3, 3.4, -4.72), (.08, 1.9, .04), (250, 232, 208))
    box(L, I, (1.3, 3.4, -4.72), (2.0, .08, .04), (250, 232, 208))
    box(L, I, (-2.0, .45, -2.8), (2.4, .5, 3.6), (122, 72, 46))
    box(L, I, (-2.0, .8, -2.7), (2.2, .3, 3.3), (58, 120, 214))
    box(L, I, (-2.0, 1.04, -4.0), (1.6, .22, .7), (255, 246, 232))
    box(L, I, (-2.0, 1.2, -4.6), (2.5, 1.9, .2), (122, 72, 46))
    box(L, I, (2.7, .5, -3.8), (1.0, 1.0, .8), (150, 90, 54))
    box(L, I, (2.7, 1.3, -3.8), (.14, .6, .14), (60, 44, 56))
    box(L, I, (2.7, 1.75, -3.8), (.7, .5, .7), (255, 214, 120), e=1)
    box(L, I, (.2, .03, .8), (3.6, .04, 2.6), (214, 90, 80), fl=0)
    return np.array(L, np.float32)


def _doors():
    L, r = [], random.Random(6)
    _ground(L, (104, 138, 48), (180, 116, 64))
    for x, c in ((-2.3, (128, 76, 44)), (0, (255, 196, 40)), (2.3, (178, 58, 52))):
        for sx in (-.85, .85):
            box(L, I, (x + sx, 1.6, -3.4), (.3, 3.2, .4), (138, 96, 76))
        box(L, I, (x, 3.35, -3.4), (2.0, .34, .44), (138, 96, 76))
        box(L, I, (x, 1.55, -3.45), (1.4, 3.1, .18), c)
        for y in (.7, 2.3):
            box(L, I, (x, y, -3.34), (.95, .95, .04), (c[0] * .8, c[1] * .8, c[2] * .8))
        box(L, I, (x + .45, 1.55, -3.28), (.16, .16, .12), (255, 240, 180), e=1)
    for x in (-7, -5, 5, 7):
        pine(x + r.uniform(-.4, .4), -8, 1.3)
    return np.vstack([np.array(L, np.float32)])


def _forest():
    L, r = [], random.Random(8)
    _ground(L, (86, 122, 40), (150, 100, 56))
    start = len(ST)
    for _ in range(70):
        x, z = r.uniform(-9, 9), r.uniform(-20, -3)
        if abs(x) > 1.2 or z < -9:
            pine(x, z, r.uniform(1.0, 1.9))
    trees = ST[start:]
    del ST[start:]
    return np.array(L + trees, np.float32)


def _doors_with_trees():
    start = len(ST)
    base = _doors()
    trees = ST[start:]
    del ST[start:]
    return np.vstack([base, np.array(trees, np.float32)])


SETS = {"valley": _valley, "cave": _valley, "street": _street, "night": _valley,
        "bedroom": _bedroom, "doors": _doors_with_trees, "forest": _forest}


def _set(name):
    if name not in WALLS:
        if name in PLACES:
            still, MOVING[name] = PLACES[name]()
            WALLS[name] = np.array(still, np.float32)
        else:
            WALLS[name] = SETS[name]()
    return WALLS[name]


def frame(shot, words, t, lt, dur, talking):
    """One frame for the renderer. shot: set, mood, action, cam, monster (the mammoth), no."""
    place, mood, action, no = shot["set"], shot["mood"], shot["action"], shot["no"]
    p = lt / max(dur, .1)
    low = words.lower()
    mode = 1 if place == "night" else 2 if place in ("bedroom", "office", "shop", "kitchen") else 0
    L = []
    if place in ("valley", "cave", "night", "doors", "forest"):
        ambient_parts = []
        ambient(ambient_parts, t)
        if place in ("doors", "forest"):          # no waterfall or camp fire here
            ambient_parts = [b for b in ambient_parts if not (3 < b[3] < 6 and b[11] < -15) and not (abs(b[3] - 1.75) < 1.2 and abs(b[11] - 3.5) < 1.2)]
        L += ambient_parts
    elif place == "street" or place in ("city", "beach", "desert", "snow", "park"):
        ambient_parts = []
        ambient(ambient_parts, t)
        L += [b for b in ambient_parts if b[7] > 8]        # clouds and birds only

    _set(place)
    if MOVING.get(place):
        MOVING[place](L, t)

    x, z, turn = 0.0, 1.0, .12 * math.sin(t * .8)
    o = dict(who="grug")
    if action in ("walk", "run"):
        speed = 11 if action == "run" else 7
        z = -.2 + (2.0 if action == "run" else 1.3) * p
        o["stride"] = .55 * math.sin(t * speed)
        o["dip"] = abs(math.sin(t * speed)) * (.1 if action == "run" else .05)
        o["larm"] = (-.6 * math.sin(t * speed), 0, -.5)
        o["rarm"] = (.6 * math.sin(t * speed), 0, .4)
    elif action == "wave":
        o["rarm"] = (0, 0, 2.5 + .35 * math.sin(t * 10))
    elif action == "point":
        o["rarm"] = (-1.45, 0, .35)
    elif action == "think":
        o["rarm"] = (-1.9, 0, -.35)
        o["tilt"] = .12
        o["eye"] = (.04, .035)
    elif action == "jump":
        o["dip"] = abs(math.sin(min(lt, 1.4) * 4.5)) * .7
        o["rarm"] = (0, 0, 2.4)
    else:
        o["rarm"] = (-.35 + .25 * math.sin(t * 3.3), 0, .7 + .2 * math.sin(t * 2.1))
    if mood == "scared":
        o["open"] = True
        o["eye"] = (.04 * math.sin(t * 9), 0)
    if talking and words[:1] in "\"'“‘":          # the mouth moves only for a character's own words
        o["open"] = math.sin(lt * 15) > 0
    if "club" in low and "no club" not in low:
        o["fish"] = False
    if "fish" in low:
        o["fish"] = True
    o.update(x=x, z=z, turn=turn)
    hand = grug(L, t, o)
    if "berr" in low and action not in ("think", "wave", "point", "jump"):
        basket(L, (float(hand[0]), float(hand[1]) + .2, float(hand[2]) + .1), heap=8)
    if place in ("street", "night", "bedroom", "city", "office", "shop", "beach", "park", "kitchen") and shot["cam"] == "wide" and not shot["monster"]:
        grug(L, t + 1.3, dict(who="dave", x=-2.0, z=-.4, turn=.45, noitem=True, rarm=(0, 0, 2.4 + .3 * math.sin(t * 9)) if no == 0 else (-.3, 0, .5)))
    beast = shot["monster"] or "mammoth" in low
    if beast:
        mammoth(L, 2.2 - 2.4 * p, -2.6, -1, t / .62, s=1.05)

    dist, ey, ty = {"wide": (14.0, 4.6, 2.0), "mid": (9.5, 3.4, 2.1), "close": (6.2, 3.1, 2.55)}[shot["cam"]]
    if beast:
        dist, ey, ty = max(dist, 14.0), 4.4, 2.3
    if place in ("bedroom", "kitchen"):
        dist = min(dist, 11.0)
    ease_in = 1 - (1 - min(lt / .35, 1)) ** 3
    dist *= 1.14 - .14 * ease_in - .08 * p         # snap in on each cut, then push
    a = (-.2, .15, -.08, .22)[no % 4] * (.6 if shot["cam"] == "close" else 1) + .07 * p * (1 if no % 2 else -1)
    sx = sy = 0.0
    if mood == "scared":
        k = .012 + (.07 * max(0, 1 - lt / .4) if action == "jump" else 0)
        sx, sy = k * math.sin(t * 31), k * math.sin(t * 43)
    cam = (math.sin(a) * dist + sx, ey + sy, z + math.cos(a) * dist, x + sx, ty + sy, z, 40)
    boxes = np.vstack([_set(place), np.array(L, np.float32)])
    return np.array([*cam, mode, len(boxes)], np.float32).tobytes() + boxes.tobytes()


def post(frame_rgb):
    """Soft glow and a little extra colour."""
    h, w = frame_rgb.shape[:2]
    small = cv2.resize(frame_rgb, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    bright = cv2.GaussianBlur(cv2.subtract(small, (195, 195, 195, 0)), (0, 0), w / 154)
    out = cv2.addWeighted(frame_rgb, 1, cv2.resize(bright, (w, h)), .7, 0)
    hsv = cv2.cvtColor(out, cv2.COLOR_RGB2HSV)
    hsv[..., 1] = cv2.multiply(hsv[..., 1], 1.08)
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)
