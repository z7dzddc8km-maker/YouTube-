"""Characters, sets and cameras. Everything here is original."""
import math, random
import numpy as np

I = np.eye(3)


def rot(yaw=0.0, pitch=0.0, roll=0.0):
    cy, sy, cp, sp, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
    Y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    X = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
    Z = np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]])
    return Y @ X @ Z


def rgb(h):
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


class Node:
    """A joint: children are placed relative to it."""
    def __init__(self, out, pos=(0, 0, 0), m=I):
        self.out, self.pos, self.m = out, np.array(pos, float), m

    def joint(self, pos, **turn):
        return Node(self.out, self.pos + self.m @ np.array(pos, float), self.m @ rot(**turn))

    def box(self, pos, size, colour, r=0.03, glow=0.0, pat=0, **turn):
        p = self.pos + self.m @ np.array(pos, float)
        m = self.m @ rot(**turn) if turn else self.m
        h = [s / 2 for s in size]
        r = r if r < 0 else min(r, min(h) * .98)
        self.out.append([*p, *h, *m.flatten(), *rgb(colour), glow, r, pat])

    def ball(self, pos, size, colour, glow=0.0, pat=0, **turn):
        self.box(pos, size, colour, r=-1, glow=glow, pat=pat, **turn)


HERO = dict(shirt="7b2fe0", pants="8d94a3", skin="b9784e", hair="1c1410", shoes="8a3b22")
# the channel's main character (see BRAND.md). One solid shade per part: no cloth grain.
CAVEMAN = dict(shirt="c8865a", pants="e39a35", skin="c8865a", hair="3a2416", shoes="c8865a", cave=True, bend=True)
FRIEND = dict(shirt="f2862a", pants="3b62b5", skin="f1c49a", hair="7a4522", shoes="eeeeee")


MOUTH = None      # 0..1 from the narrator's loudness; None = automatic


def person(out, x, z, yaw, t, mood, look, action="talk", talking=False, lt=0.0, seed=0):
    s = math.sin
    ph = t + seed * 1.7
    lean, twist, y, hop = 0.0, 0.0, 0.0, 0.0
    # arms: (forward swing, sideways lift); legs: forward swing
    arm = {-1: [0.0, .08], 1: [0.0, .08]}
    leg = {-1: 0.0, 1: 0.0}
    head = dict(yaw=.12 * s(ph * 1.3), pitch=.05 * s(ph * 2.1), roll=.04 * s(ph * .9))
    if action in ("walk", "run"):
        sp, amp = (13, 1.0) if action == "run" else (7.5, .55)
        for k in (-1, 1):
            leg[k] = amp * k * s(look.get("gait", ph * sp))
            arm[k] = [-amp * k * s(look.get("gait", ph * sp)), .1 if action == "walk" else .2]
        y = abs(s(ph * sp)) * (.14 if action == "run" else .06)
        lean = .25 if action == "run" else .06
    elif action == "wave":
        arm[1] = [0.0, 2.45 + .35 * s(ph * 10)]
    elif action == "point":
        arm[1] = [1.5 + .05 * s(ph * 4), .12]
        twist = -.15
        head["yaw"] = -.1
    elif action == "think":
        arm[1] = [2.1, -.35]
        head.update(pitch=-.1 + .05 * s(ph), roll=.15)
    elif action == "jump":
        j = max(0, 1 - lt / .55)
        hop = math.sin(min(lt / .55, 1) * math.pi) * .6 if lt < .55 else 0
        for k in (-1, 1):
            arm[k] = [.5, 1.2 + .9 * j + .12 * s(ph * 16)]
            leg[k] = .5 * j * k
    else:  # talk with the hands
        if talking:
            arm[1] = [.55 + .5 * s(ph * 4.3), .35 + .25 * s(ph * 3.1)]
            arm[-1] = [.3 + .35 * s(ph * 3.4 + 2), .25 + .2 * s(ph * 2.3 + 1)]
            y = abs(s(ph * 6.5)) * .035
        else:
            arm = {k: [.05 * s(ph * 2 + k), .1] for k in (-1, 1)}
    if mood == "scared" and action not in ("run", "jump", "point", "walk"):
        arm = {k: [1.15 + .06 * s(ph * 30), .55] for k in (-1, 1)}
        lean = -.12
    if mood == "angry" and talking:
        lean = .14

    bend = look.get("bend", False)       # knees and elbows
    knee = {-1: .05, 1: .05}
    elbow = {-1: .3, 1: .3}
    if bend:
        if action in ("walk", "run"):
            sp, amp = (13, 1.0) if action == "run" else (7.5, .55)
            for k in (-1, 1):
                knee[k] = .1 + 1.3 * amp * max(0, k * math.cos(look.get("gait", ph * sp)))
                elbow[k] = (1.2 if action == "run" else .45) + .3 * max(0, -k * s(ph * sp - .7))
        elif action == "jump":
            for k in (-1, 1):
                knee[k] = 1.1 * max(0, 1 - lt / .18) + .8 * hop
                elbow[k] = .5
        elif action in ("think", "wave", "talk"):
            for k in (-1, 1):
                elbow[k] = .35 + (.55 + .4 * s(ph * 5 + k) if talking or action != "talk" else 0)
    cave = look.get("cave", False)
    swing = look.get("swing")             # (arm angle, club angle) for a two-beat hit
    side = 1 if swing else -1             # which hand holds the club
    club = cave and not look.get("noclub")
    sway = 0.0
    if bend:
        if action in ("walk", "run"):
            sp = 13 if action == "run" else 7.5
            twist += .14 * s(ph * sp)
            sway = .045 * s(ph * sp)
            head["yaw"] -= .1 * s(ph * sp)          # eyes stay on the path
            head["pitch"] += .05 * abs(s(ph * sp))
        elif action in ("talk", "wave", "point", "think"):
            sway = .035 * s(ph * 1.6)
            twist += .06 * s(ph * 1.1)
        if club and action not in ("run", "jump"):
            arm[-1] = [.2 + .06 * s(ph * 2), .16]   # club held still and close
            elbow[-1] = .95
    if swing:
        arm[side], elbow[side] = [swing[0], .1], .25
    forearm = {}
    first = len(out)
    root = Node(out, (x, y + hop + .012 * s(ph * 2.4), z), rot(yaw))
    shake = .012 * s(ph * 47) if mood == "scared" else 0
    for k in (-1, 1):
        hip = root.joint((k * .2, .86, 0), pitch=-leg[k])
        if bend:
            hip.box((0, -.21, 0), (.37, .48, .38), look["pants"], r=.1, pat=0 if bend else 3)
            kn = hip.joint((0, -.43, 0), pitch=knee[k])
            kn.box((0, -.15, 0), (.34, .38, .35), look["pants"], r=.1, pat=0 if bend else 3)
            kn.box((0, -.29, .02), (.37, .26, .42), look["shoes"], r=.09)
        else:
            hip.box((0, -.3, 0), (.37, .62, .38), look["pants"], r=.06, pat=0 if bend else 3)
            hip.box((0, -.72, .02), (.37, .26, .42), look["shoes"], r=.09)
    body = root.joint((shake, .86, 0), pitch=lean, yaw=twist, roll=sway)
    body.box((0, .48, 0), (.86, .94, .46), look["shirt"], r=.09, pat=0 if bend else 3)
    body.box((0, .93, .2), (.3, .07, .1), look["skin"], r=.03)
    for k in (-1, 1):
        sh = body.joint((k * .58, .82, 0), pitch=-arm[k][0], roll=k * arm[k][1])
        if bend:
            sh.box((0, -.17, 0), (.3, .46, .34), look["shirt"], r=.1, pat=0 if bend else 3)
            el = sh.joint((0, -.4, 0), pitch=-elbow[k])
            el.box((0, -.17, 0), (.27, .34, .3), look["skin"], r=.08)
            el.box((0, -.44, .01), (.31, .22, .34), look["skin"], r=.07)     # block hand
            forearm[k] = el
        else:
            sh.box((0, -.2, 0), (.3, .52, .34), look["shirt"], r=.09, pat=0 if bend else 3)
            sh.box((0, -.62, 0), (.28, .38, .31), look["skin"], r=.09)

    if cave:   # fur tunic over one shoulder, belt and spots
        fur, spot = look["pants"], "5a3418"
        body.box((0, .35, 0), (.9, .7, .5), fur, r=.09)
        body.box((-.24, .82, 0), (.3, .42, .5), fur, r=.08, roll=-.25)
        body.box((0, .04, 0), (.92, .13, .52), spot, r=.04)
        for sx, sy, d in ((-.27, .52, .15), (.2, .32, .19), (-.1, .19, .1), (.3, .59, .11), (-.25, .87, .1)):
            body.ball((sx, sy, .255), (d, d * .8, .03), spot)

    hd = body.joint((0, .98, 0), **head)
    hd.box((0, .39, 0), (.82, .76, .72), look["skin"], r=.24)
    hair = look["hair"]
    rnd = random.Random(seed + 11)
    if bend:       # a few big clean blocks
        hd.box((0, .76, -.03), (.9, .26, .82), hair, r=.11)
        hd.box((0, .44, -.33), (.9, .68, .24), hair, r=.11)
        for tx, ty, tz, w, roll in ((-.28, .9, .08, .3, .3), (.02, .95, -.04, .36, -.12), (.3, .89, .1, .28, -.35)):
            hd.box((tx, ty, tz), (w, .2, .42), hair, r=.08, roll=roll)
        for k in (-1, 1):
            hd.box((k * .42, .55, -.04), (.11, .46, .56), hair, r=.05)
        hd.box((0, .7, .35), (.66, .12, .1), hair, r=.05)
    else:
        hd.ball((0, .72, -.06), (.94, .48, .86), hair)
        hd.box((0, .42, -.34), (.88, .66, .24), hair, r=.11)
        for _ in range(46):
            a, b = rnd.uniform(0, math.tau), rnd.uniform(.05, 1.25)
            px, py, pz = .46 * s(b) * math.cos(a), .66 + .3 * math.cos(b), .42 * s(b) * s(a) - .05
            if pz > .22 and py < .78:
                continue
            d = rnd.uniform(.2, .3)
            hd.ball((px, py, pz), (d, d, d), hair)
    blink = (t + seed * 1.3) % 2.9 < .12
    wide = 1.2 if mood == "scared" else 1.0
    for k in (-1, 1):
        ex = k * .185
        hd.ball((ex, .43, .355), (.25 * wide, .03 if blink else .27 * wide, .06), "ffffff", glow=0.97)
        if not blink:
            look_x = .025 * s(ph * .8)
            small = .7 if mood == "scared" else 1.0
            hd.ball((ex + look_x - k * .015, .425, .387), (.12 * small, .14 * small, .025), "17110e", glow=.6)
            hd.ball((ex + look_x + .015, .46, .402), (.035, .035, .012), "ffffff", glow=1.0)
        brow = {"scared": (.645, -k * .3), "angry": (.585, k * .45), "happy": (.62, -k * .08)}[mood]
        hd.box((ex, brow[0] + (.02 if talking and s(ph * 5) > .6 else 0), .365), (.22, .05, .04), hair, r=.02, roll=brow[1])
    if cave:   # smooth beard, nose and club
        hd.box((0, -.04, .26), (.76, .27, .32), hair, r=.11)
        for k in (-1, 1):
            hd.box((k * .36, .17, .28), (.15, .46, .22), hair, r=.07)
            hd.box((k * .1, .255, .39), (.2, .08, .08), hair, r=.035, roll=-k * .18)
        hd.ball((0, .325, .42), (.17, .13, .12), "b8724a")
        if club:
            lean_to = swing[1] if swing else .45
            wrist = forearm[side].joint((0, -.44, .01), pitch=lean_to + arm[side][0] + elbow[side],
                                        roll=-side * arm[side][1] - side * .22)
            wrist.box((0, .2, 0), (.13, .9, .13), "7a4a25", r=.05)           # handle through the fist
            wrist.box((0, -.25, 0), (.18, .09, .18), "4a2c14", r=.03)        # end cap
            wrist.box((0, .72, 0), (.36, .52, .36), "8a572e", r=.13)         # club head
            wrist.box((0, .56, 0), (.39, .08, .39), "4a2c14", r=.03)
            wrist.box((0, 0, .1), (.32, .2, .14), look["skin"], r=.06)       # fingers round it
    lid = look.get("lid", 0)              # 0 open, .5 sleepy
    if lid > 0 and not blink:
        for k in (-1, 1):
            hd.box((k * .185, .43 + .14 * (1 - lid), .42), (.28, .28 * lid, .05), look["skin"], r=.02)
    if look.get("hold") and bend:
        look["hold"](forearm[1].joint((0, -.44, .01)))
    mouth = abs(s(ph * 15)) * abs(s(ph * 6.1)) if talking else 0
    if MOUTH is not None and talking:
        mouth = MOUTH
    if mood == "scared":
        hd.ball((0, .17, .355), (.19, .2 + .08 * mouth, .04), "3d0f12", glow=.9)
    elif talking and mouth > .12:
        hd.ball((0, .18, .355), (.24, .06 + .16 * mouth, .04), "3d0f12", glow=.9)
        hd.box((0, .2 + .06 * mouth, .372), (.14, .03, .02), "ffffff", r=.01, glow=.9)
    elif cave and mood == "happy":   # one smooth smile line
        for i in range(-30, 31):
            u = i / 30
            hd.ball((u * .15, .15 + .07 * u * u, .365), (.04, .04, .03), "3a1410", glow=.7)
    else:  # curved line: smile or frown
        bend = 1 if mood == "happy" else -1
        for i in range(-3, 4):
            hd.ball((i * .043, .17 + bend * .0075 * i * i, .36), (.062, .034, .03), "3a1410", glow=.7)
    if cave:
        for o in out[first:]:
            o[-1] = 0


def creature(out, x, z, t, lt=0.0):
    """Tall grey stranger with glowing eyes."""
    s = math.sin
    reach = min(lt / 1.6, 1)
    root = Node(out, (x, 0, z + .6 * reach), rot(.06 * s(t)))
    skin, dark = "6b6d78", "4b4c56"
    for k in (-1, 1):
        root.box((k * .27, 1.2, 0), (.2, 2.4, .2), dark, r=.09)
    body = root.joint((0, 2.35, 0), pitch=.12 + .2 * reach, roll=.05 * s(t * 1.3))
    body.box((0, .65, 0), (.82, 1.35, .38), dark, r=.16)
    for k in (-1, 1):
        sh = body.joint((k * .52, 1.2, 0), pitch=-(.2 + 1.0 * reach), roll=k * .2)
        sh.box((0, -.65, 0), (.17, 1.35, .17), skin, r=.08)
        el = sh.joint((0, -1.3, 0), pitch=-.4 * reach)
        el.box((0, -.5, 0), (.15, 1.05, .15), skin, r=.07)
        for f in (-1, 0, 1):
            el.box((f * .09, -1.14, 0), (.05, .34, .05), skin, r=.02, roll=f * .25)
    hd = body.joint((0, 1.35, .05), roll=.28 * s(t * .8), pitch=.1)
    hd.box((0, .38, 0), (.78, .78, .66), skin, r=.28)
    for k in (-1, 1):
        hd.ball((k * .19, .46, .32), (.2, .13, .06), "ff2418", glow=1.4)
    for i in range(-4, 5):
        hd.box((i * .06, .16 + .006 * i * i, .34), (.035, .09, .03), "ece2c4", r=.012, glow=.85)


def _windows(n, x, y0, z, cols, rows, lit, rnd, dx=.95, dy=1.35):
    for i in range(cols):
        for j in range(rows):
            px, py = x + (i - (cols - 1) / 2) * dx, y0 + j * dy
            on = lit and rnd.random() < .7
            n.box((px, py, z), (.66, .92, .08), "eef0f8", r=.02)
            n.box((px, py, z + .05), (.52, .78, .04), "ffd978" if on else "8fc4ee", r=.01, glow=1.12 if on else 0)
            n.box((px, py, z + .08), (.05, .78, .02), "eef0f8", r=.005)
            n.box((px, py - .5, z + .06), (.8, .09, .14), "eef0f8", r=.02)


def _lamp(n, x, z, night):
    n.box((x, 1.5, z), (.12, 3.0, .12), "23252e", r=.05)
    n.ball((x, 3.2, z), (.44, .44, .44), "ffcf70", glow=1.5 if night else 0)
    n.box((x, 3.47, z), (.5, .1, .5), "23252e", r=.04)


def _tree(n, x, z, rnd, leaf):
    hh = rnd.uniform(1.6, 3.2)
    n.box((x, hh / 2, z), (.34, hh, .34), "6a4128", r=.12)
    for dx, dy, d in ((0, .55, 1.7), (-.55, .1, 1.1), (.55, .2, 1.15), (0, 1.25, 1.05)):
        n.ball((x + dx, hh + dy, z + rnd.uniform(-.2, .2)), (d, d * .92, d), rnd.choice(leaf))


def _castle(n, night):
    for x, h in ((-6.2, 6.5), (-3.6, 8.6), (3.6, 8.6), (6.2, 6.5), (0, 10.5)):
        z = -17 if x else -18.5
        n.box((x, h / 2, z), (1.7, h, 1.7), "6f79d8", r=.55)
        n.box((x, h + .1, z), (2.0, .35, 2.0), "e8e4f4", r=.1)
        for i in range(6):
            w = 2.0 * (1 - i / 6.3)
            n.box((x, h + .42 + i * .34, z), (w, .36, w), "f7a722", r=w * .3)
        for y in (h - 1, h - 2.6, h - 4.2):
            n.box((x, y, z + .88), (.36, .7, .08), "ffd978", r=.05, glow=1.15 if night else 0)
    n.box((0, 2.2, -17.6), (13, 4.4, 1.2), "8089e0", r=.1, pat=1)


def street(night):
    o, rnd = [], random.Random(3)
    n = Node(o)
    n.box((0, -.5, 0), (80, 1, 80), "a9a49c" if not night else "8f8c9e", r=0, pat=1)
    n.box((0, .005, 4), (4.4, .02, 40), "4a4d5c", r=0)
    for k in (-1, 1):
        n.box((k * 2.32, .05, 4), (.24, .1, 40), "d9d6d0", r=.04)
    for i in range(10):
        n.box((0, .02, -3 + i * 1.6), (.14, .02, .8), "ffdf4a", r=0)
    _castle(n, night)
    for x, col, hh in ((-9.2, "c4604a", 5.2), (-5.1, "e0a93c", 4.2), (5.1, "4f9d93", 4.6), (9.2, "9569bd", 5.6)):
        n.box((x, hh / 2, -6.5), (3.8, hh, 2.2), col, r=.04, pat=1)
        n.box((x, hh + .14, -6.5), (4.1, .3, 2.5), "3b3550", r=.1)
        n.box((x, hh + .42, -6.5), (3.4, .26, 2.0), "4a4364", r=.1)
        _windows(n, x, 2.5, -5.36, 3, 2, night, rnd, dy=1.4)
        n.box((x - .7, .8, -5.36), (.9, 1.6, .1), "5b3420", r=.04, pat=2)
        n.box((x + .7, .95, -5.36), (1.3, 1.1, .06), "ffd978" if night else "a8d6f4", r=.02, glow=1.1 if night else 0)
        n.box((x, 1.85, -5.15), (3.5, .18, .55), "e8425a", r=.07)
    for k in (-1, 1):
        _lamp(n, k * 3.0, -2.6, night)
        _lamp(n, k * 3.0, 3.5, night)
        _tree(n, k * 3.1, -5.0, rnd, ["3fae4a", "56c24f"])
    if night:
        return o, rgb("070d38"), rgb("3a3f96"), .26, .012, .66
    return o, rgb("3f93ee"), rgb("cfe9ff"), .6, .004, .56


def doors():
    """Four glowing doors in front of the castle."""
    o, top, low, sun, fog, amb = street(True)
    n = Node(o)
    for i, (col, glow) in enumerate((("9a5a28", 0), ("34f05a", 1.3), ("38c8ff", 1.35), ("ffd818", 1.45))):
        x = (i - 1.5) * 1.35
        n.box((x, 1.3, -3.6), (1.16, 2.6, .2), col, r=.05, glow=glow, pat=2 if not glow else 0)
        n.box((x, 2.66, -3.55), (1.3, .14, .3), "ece8ff", r=.04)
        for px in (-.26, .26):
            for py in (.75, 1.85):
                n.box((x + px, py, -3.47), (.36, .82, .06), "7a4318" if not glow else "ffffff", r=.03, glow=0 if not glow else 1.02)
        n.ball((x + .42, 1.25, -3.42), (.13, .13, .13), "ffe680", glow=1.1)
    return o, top, low, sun, fog, amb


def bedroom():
    o = []
    n = Node(o)
    n.box((0, -.5, 0), (16, 1, 14), "b06a3c", r=0, pat=2)
    n.box((0, 4, -3.3), (16, 8, .4), "5673c4", r=0)
    for k in (-1, 1):
        n.box((k * 5.2, 4, 1), (.4, 8, 14), "4a63ae", r=0)
    n.box((0, .22, -3.06), (10, .44, .14), "eee8f8", r=.04)
    n.ball((0, .02, .2), (4.2, .06, 3.0), "e8507a")
    n.box((-2.1, .35, -2.1), (2.3, .5, 1.9), "7a4526", r=.1)
    n.box((-2.1, .72, -2.1), (2.2, .34, 1.8), "f4f2ff", r=.14)
    n.box((-1.8, .93, -2.1), (1.6, .2, 1.86), "3f6ae0", r=.09, pat=3)
    n.box((-2.85, .98, -2.1), (.55, .24, 1.2), "ffffff", r=.11)
    n.box((-3.3, 1.0, -2.1), (.2, 1.3, 2.0), "7a4526", r=.08)
    n.box((2.1, .45, -2.7), (.9, .9, .7), "7a4526", r=.08)
    n.box((2.1, 1.12, -2.7), (.1, .44, .1), "2e8a50", r=.04)
    n.box((2.1, 1.54, -2.7), (.66, .46, .66), "ffc86a", r=.18, glow=1.5)
    n.box((.1, 3.0, -3.08), (2.0, 1.9, .06), "101c58", r=0, glow=1.0)
    n.ball((.55, 3.45, -3.02), (.42, .42, .04), "fff4c8", glow=1.3)
    for bx, by, bw, bh in ((0, 0, .1, 1.9), (0, 0, 2.0, .1), (0, 1.0, 2.3, .18), (0, -1.0, 2.3, .18), (-1.07, 0, .16, 2.1), (1.07, 0, .16, 2.1)):
        n.box((.1 + bx, 3.0 + by, -3.0), (bw, bh, .1), "f4efe4", r=.03)
    for i, col in enumerate(("ff5a5a", "ffd23f", "4ad66d", "3fa9ff", "c46bff") * 3):
        n.box((-3.4 + i * .48, 4.45 + .07 * math.sin(i * 1.7), -3.02), (.3, .3, .06), col, r=.06)
    return o, rgb("101830"), rgb("101830"), .14, .0, .74


def forest():
    o, rnd = [], random.Random(7)
    n = Node(o)
    n.box((0, -.5, 0), (80, 1, 80), "357a45", r=0)
    for _ in range(24):
        x, z = rnd.uniform(-11, 11), rnd.uniform(-15, -3.5)
        _tree(n, x, z, rnd, ["23604a", "2b7356", "1d5040"])
    for _ in range(40):
        x, z = rnd.uniform(-6, 6), rnd.uniform(-3, 5)
        n.ball((x, .08, z), (.3, .26, .3), rnd.choice(["3f9a4c", "4fae52"]))
    for _ in range(14):
        n.ball((rnd.uniform(-5, 5), rnd.uniform(.5, 3.2), rnd.uniform(-5, 0)), (.05, .05, .05), "d8ff7a", glow=1.15)
    n.ball((-4.5, 8.5, -16), (1.7, 1.7, .2), "eef2ff", glow=1.1)
    return o, rgb("060c34"), rgb("1c3a8a"), .34, .024, .68


SETS = {"street": lambda: street(False), "night": lambda: street(True), "doors": doors,
        "bedroom": bedroom, "forest": forest}
