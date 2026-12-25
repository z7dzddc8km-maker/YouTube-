"""Short: The Tall Ones. Reuses film.py's characters and places without changing them.

    python3 tallones.py full            make "tallones.mp4" (needs internet for the voice)
    python3 tallones.py stills --test   test pictures (sheet.jpg), --at 0.0-1.0
"""
import math, os, random, subprocess, sys, wave
import numpy as np
import film, world
from world import Node, rgb, rot
from film import FPS, H, W, SR, S, GRUG, GUY, man, fire, ease, lerp

SKIN = "c8865a"
OONA = dict(shirt="b5483a", pants=SKIN, skin=SKIN, hair="8a3a18", shoes=SKIN, bend=True)   # dress = the shirt, so it moves with her
NOCLUB = dict(GRUG, noclub=True)
EAST, WEST = math.pi / 2, -math.pi / 2
BARK, BARK2, MOSS = "6e4a32", "553724", "5fae4c"

def giant(o, x, z, t, yaw=0.0, walk=None, look_down=0.0, lift=None, s=1.0, open_=False):
    """Walking pine: bark legs, boulder feet, closed eyes. lift = height of the right foot in the air."""
    n0 = len(o)
    root = Node(o, (0, 0, 0))
    ph = walk if walk is not None else 0.0
    bob = .18 * abs(S(ph)) if walk is not None else .05 * S(t * 1.3)
    for k in (-1, 1):
        sw = .38 * k * S(ph) if walk is not None else 0.0
        up = max(0, k * math.cos(ph)) * .9 if walk is not None else 0.0
        fx, fy, fz = k * 1.15, up, sw * 4
        if lift is not None and k == 1: fy, fz = lift[0], lift[1]
        hip = np.array((k * .8, 5.2 + bob, 0.0)); foot = np.array((fx, fy + .7, fz))
        lifted = lift is not None and k == 1
        knee = (hip + foot) / 2 + (np.array((1.3, .7, -.3)) if lifted else np.array((0, 0, .18)))
        for p0, p1, w, col in ((hip, knee, .95, BARK), (knee, foot, .8, BARK2)):
            d = p1 - p0; L = np.linalg.norm(d)
            limb = root.joint(tuple(p0), pitch=-math.atan2(d[2], -d[1]), roll=math.atan2(d[0], math.hypot(d[1], d[2])))
            limb.box((0, -L / 2, 0), (w, L + .2, w), col, r=.3)
        root.ball(tuple(knee), (1.05, .95, 1.0), BARK)
        ft = root.joint((fx, fy, fz))
        ft.box((0, .45, .25), (1.7, .9, 2.1), "8d8f9c", r=.4)
        ft.box((0, .9, .1), (1.4, .22, 1.5), MOSS, r=.1)
        for i in (-1, 0, 1): ft.ball((i * .5, .22, 1.3), (.48, .42, .45), "7a7c8a")
    body = root.joint((0, 5.2 + bob, 0), pitch=look_down * .25, roll=.04 * S(ph if walk is not None else t * .7))
    body.box((0, 1.55, 0), (2.5, 3.2, 1.5), BARK, r=.6)
    for sx, sy, h in ((-.7, 1.4, 2.0), (.15, 2.0, 1.7), (.75, 1.0, 1.5)):
        body.box((sx, sy, .74), (.16, h, .1), BARK2, r=.05)
    for k in (-1, 1):
        body.ball((k * 1.25, 3.0, 0), (1.3, 1.1, 1.3), MOSS)
        sh = body.joint((k * 1.5, 2.8, 0), pitch=(-.3 * k * S(ph)) if walk is not None else .03 * S(t + k), roll=k * .16)
        sh.box((0, -1.5, 0), (.55, 3.0, .55), BARK, r=.22)
        sh.box((0, -3.6, 0), (.45, 1.7, .45), BARK2, r=.18)
        for f in (-1, 0, 1): sh.box((f * .22, -4.65, 0), (.15, .75, .15), BARK, r=.06, roll=f * .3)
    hd = body.joint((0, 3.15, .15), pitch=look_down * .5, yaw=.08 * S(t * .6))
    hd.box((0, .95, 0), (2.0, 1.9, 1.6), "8a6344", r=.65)
    for k in (-1, 1):
        hd.box((k * .45, 1.05, .82), (.55, .13, .08), "2a1a12", r=.05, roll=k * .14)
        hd.box((k * .45, 1.42, .8), (.7, .2, .14), MOSS, r=.08, roll=-k * .18)
    hd.box((0, .72, .9), (.36, .55, .35), BARK, r=.16)
    hd.box((0, .28, .8), (.75, .1, .1), "2a1a12", r=.04)
    for i, (w, y) in enumerate(((3.2, 2.05), (2.5, 2.7), (1.8, 3.3), (1.0, 3.85))):
        hd.box((0, y, -.1), (w, .7, w * .72), ("2f7a44", "3a8f50")[i % 2], r=.3)
    # turn and place the whole giant
    R = rot(yaw)
    for b in o[n0:]:
        p = R @ (np.array(b[0:3]) * s); b[0], b[1], b[2] = p[0] + x, p[1], p[2] + z
        b[3] *= s; b[4] *= s; b[5] *= s
        b[6:15] = list((R @ np.array(b[6:15]).reshape(3, 3)).flatten())
        if b[19] > 0: b[19] *= s

def steve(o, x, y, z, s=1.0):
    n = Node(o, (x, y, z))
    n.box((0, .38 * s, 0), (.95 * s, .76 * s, .7 * s), "9096a8", r=.3 * s)
    for k in (-1, 1):
        n.ball((k * .18 * s, .48 * s, .35 * s), (.2 * s, .2 * s, .06), "ffffff", glow=.97)
        n.ball((k * .17 * s, .47 * s, .39 * s), (.09 * s, .09 * s, .03), "17110e", glow=.6)
    n.box((0, .24 * s, .36 * s), (.26 * s, .035 * s, .03), "3a3c48", r=.01)

def tent(o, x, z, col):
    n = Node(o, (x, 0, z))
    for i in range(5):
        w = 2.4 - i * .45
        n.box((0, .22 + i * .4, 0), (w, .42, w * .8), col, r=.12)
    n.box((0, .5, .98), (.6, 1.0, .1), "2a1a12", r=.2)
    for k in (-1, 1): n.box((k * .1, 2.3, 0), (.09, .7, .09), "7a4a25", r=.03, roll=-k * .4)

def zz(o, x, y, z, t):
    for i in range(3):
        q = (t * .5 + i / 3) % 1; d = .15 + q * .2
        for dx, dy, w, h, r in ((0, .5, 1, .22, 0), (0, 0, .25, 1, -.6), (0, -.5, 1, .22, 0)):
            Node(o).box((x - q * .5 + dx * d, y + q + dy * d, z), (d * w, d * h, .05), "cfe0ff", r=.01, glow=1.1, roll=r)

def noise_marks(o, x, y, z, t, seed=0):
    """Loud: short bright dashes bursting outwards, kept above heads."""
    for i in range(6):
        q = (t * 2.2 + i / 6 + seed * .17) % 1
        a = -1.3 + i * .52
        Node(o).box((x + S(a) * (.3 + q), y + math.cos(a) * (.3 + q) * .8, z), (.1, .38 * (1 - q) + .05, .06),
                    ("ffd818", "ff5a5a", "58d8ff")[i % 3], r=.03, glow=1.15, roll=-a)

def bone(o, x, y, z, roll):
    n = Node(o, (x, y, z))
    n.box((0, 0, 0), (.12, .8, .12), "f4efe0", r=.05, roll=roll)
    for k in (-1, 1): n.ball((-S(roll) * .4 * k, math.cos(roll) * .4 * k, 0), (.24, .24, .2), "f4efe0")

# ---------- the places ----------
def bedroom(dark):
    o, top, low, sun, fog, amb = world.bedroom()
    if dark:
        for b in o:
            if b[18] > 1.2 and b[1] < 2: b[18] = 0
        return o, top, low, .03, fog, .27
    return o, top, low, sun, fog, amb

def coat(o, x, z):
    n = Node(o, (x, 0, z))
    n.box((0, 1.6, -.1), (.14, 3.2, .14), "5b3420", r=.05); n.box((0, .08, -.1), (1.0, .14, .7), "5b3420", r=.05)
    n.box((0, 2.05, 0), (1.05, 1.9, .4), "4a5568", r=.22)
    n.ball((0, 3.28, .02), (.82, .8, .6), "4a5568")
    for k in (-1, 1): n.box((k * .62, 2.1, 0), (.28, 1.6, .3), "404a5c", r=.12, roll=k * .1)
    n.box((0, 2.0, .22), (.05, 1.6, .03), "2c3444", r=.01)

def camp_set():
    o, top, low, sun, fog, amb = film.night()
    tent(o, -3.6, -1.8, "b98a58"); tent(o, 3.7, -2.2, "a87648"); tent(o, .2, -4.2, "c09a68")
    return o, top, low, sun, fog, amb

def big_night():
    """Forest with the near trees cleared away so the giants have room."""
    o, top, low, sun, fog, amb = film.night()
    o = [b for b in o if not (abs(b[0]) < 6.5 and -9 < b[2] < -2 and b[1] > .4)]
    return o, top, low, sun, fog * .5, amb

# ---------- shots ----------
def in_bed(o, t, lt, mood):
    man(o, GUY, -2.0, -1.7, t, lt, .65, "talk", mood, False, y=.12)
    Node(o).box((-1.85, 1.2, -1.35), (1.9, .55, 1.5), "3f6ae0", r=.22)

def wake(o, t, lt, p, talk):
    in_bed(o, t, lt, "scared"); coat(o, .9, -2.3)
    if p > .35:
        for k in (-1, 1): Node(o).ball((.9 + k * .15, 3.32, -1.87), (.11, .07, .03), "fff4c8", glow=1.2)
    return bedroom(True), (lerp(-.3, .2, p), 2.7, lerp(9.6, 8.6, p)), (-.5, 2.0, -1.8)

def lights(o, t, lt, p, talk):
    on = p > .4
    in_bed(o, t, lt, "happy" if on else "scared"); coat(o, .9, -2.3)
    if not on:
        for k in (-1, 1): Node(o).ball((.9 + k * .15, 3.32, -1.87), (.11, .07, .03), "fff4c8", glow=1.2)
    return bedroom(not on), (0, 2.8, lerp(8.8, 8.0, p)), (-.3, 2.1, -1.9)

def too(o, t, lt, p, talk):
    man(o, GRUG, 0, .5, t, lt, .2, "point", "happy", False)
    giant(o, 3.4, -9, t)
    return film.meadow(True), (lerp(-.8, .4, p), 2.2, lerp(12.5, 15.5, ease(p))), (.6, lerp(2.4, 4.6, ease(p)), -2)

def walking(o, t, lt, p, talk):
    z = lerp(-13, -8, p)
    giant(o, -2.6, z, t, .15, walk=lt * 2.6)
    giant(o, 3.6, z - 5, t, -.2, walk=lt * 2.6 + 1.7)
    return big_night(), (lerp(1.5, -1.0, p), 2.0, 12.5), (0, 4.4, -5)

def rule(o, t, lt, p, talk):
    fire(o, 0, 1.0, t) if p < .5 else None
    if p >= .5:
        for a in range(3): Node(o).box((0, .12, 1.0), (1.2, .2, .22), "6a4128", r=.09, yaw=a * 1.05)
    for x, look, yaw, sd in ((-1.9, OONA, .5, 4), (-.6, NOCLUB, .2, 0), (1.8, NOCLUB, -.55, 7)):
        man(o, look, x, .1, t, lt, yaw, "talk", "scared", False, y=-.45, seed=sd)
    man(o, dict(NOCLUB, lid=.2), .65, .4, t, lt, -.1, "point", "scared", False, y=-.45, seed=2)
    return camp_set(), (lerp(-.6, .6, p), 3.0, 10.8), (0, 1.5, 0)

def remember(o, t, lt, p, talk):
    man(o, GRUG, -.5, .3, t, lt, .3, "think" if p < .55 else "jump", "happy" if p < .55 else "scared", False, y=0)
    if p > .4:                                        # the thought of Steve
        for i, d in enumerate((.18, .28)): Node(o).ball((.5 + i * .3, 3.25 + i * .28, .3), (d, d, .08), "eef2ff", glow=1.02)
        Node(o).ball((1.55, 4.3, 0), (1.9, 1.35, .15), "eef2ff", glow=1.02)
        steve(o, 1.55, 3.85, .25, .85)
    for x in (-2.2, 2.3): zz(o, x, 1.6, -1.0, t + x)
    return camp_set(), (lerp(.5, -.2, p), 2.8, 10.4), (.3, 2.4, 0)

def sneak(o, t, lt, p, talk):
    x = lerp(-3.2, .5, ease(p / .65)); got = p > .68
    man(o, NOCLUB, x, .5, t, lt * .7, EAST * .8 if not got else .15, "walk" if not got else "jump", "happy", False)
    if got: steve(o, x, 1.15, 1.25, .7)
    else: steve(o, 1.7, 0, .5, .8)
    return film.night(), (lerp(-1.2, .3, p), 2.4, lerp(10.0, 8.6, p)), (lerp(-1.2, .3, p), 1.8, 0)

def shadow(o, t, lt, p, talk):
    man(o, NOCLUB, -.3, .8, t, lt, .25, "think" if p < .5 else "talk", "scared", False)
    steve(o, 1.0, 0, 1.2, .7)
    k = ease(p / .75)
    giant(o, -1.5, -2.2, t, .05, lift=(lerp(8.5, 4.3, k), 2.6))
    return big_night(), (.6, lerp(2.0, 1.1, ease((p - .45) / .3)), lerp(11, 12.5, p)), (0, lerp(2.0, 3.9, ease((p - .45) / .3)), 0)

def shout(o, t, lt, p, talk):
    man(o, NOCLUB, 0, .8, t, lt, .1, "jump" if lt % .7 < .55 else "talk", "scared", talk)
    if talk: noise_marks(o, 0, 3.6, .8, t)
    giant(o, -1.2, -2.2, t, .05, lift=(lerp(4.3, 3.5, p), 2.6))
    return big_night(), (lerp(.4, -.4, p), 2.0, lerp(10.5, 8.8, p)), (0, 2.6, .5)

def stops(o, t, lt, p, talk):
    man(o, NOCLUB, 0, .8, t, lt, .2, "talk", "scared", False)
    steve(o, 1.0, 0, 1.2, .7)
    giant(o, -1.2, -2.2, t, .05, lift=(3.5 + .06 * S(t * 25) * (1 - p), 2.6))
    return big_night(), (3.5, 1.4, lerp(10.5, 9.8, p)), (0, 2.6, .5)

def moves(o, t, lt, p, talk):
    man(o, NOCLUB, 0, .8, t, lt, .2 + .5 * ease(p), "talk", "scared" if p < .6 else "happy", False)
    k = ease(p / .75)
    fy = lerp(3.5, 0, ease((p - .45) / .4)) + .8 * S(math.pi * min(p / .75, 1))
    giant(o, -1.2, -2.2, t, .05, lift=(fy, 2.6), look_down=.2) if p < .1 else None
    if p >= .1:                                       # swing the foot out to the side, well clear of Grug
        n0 = len(o); giant(o, lerp(-1.2, -3.4, k), lerp(-2.2, -3.0, k), t, .05, lift=(fy, lerp(2.6, 1.0, k)), look_down=.2)
    if .84 < p:
        for i in range(10):
            q = (p - .84) / .16; a = i * .63
            Node(o).ball((-2.3 + math.cos(a) * q * 2.0, .25 + q * .4, -1.9 + S(a) * q), (.4 * (1 - q) + .05,) * 3, "c8bc98", glow=.8)
    return big_night(), (lerp(1.0, 2.2, p), 3.2, 14.5), (-.8, 2.8, -.5)

def face(o, t, lt, p, talk):
    giant(o, 0, -2, t, 0, look_down=lerp(.35, .7, ease(p)))
    return big_night(), (lerp(1.6, -1.0, p), 6.6, lerp(12.5, 9.5, ease(p))), (0, 9.0, -1.5)

def heading(o, t, lt, p, talk):
    tent(o, -2.6, 1.0, "b98a58"); tent(o, 2.7, .6, "a87648"); tent(o, .1, -.8, "c09a68")
    for x, yw in ((-.9, .3), (1.0, -.3)):
        man(o, dict(NOCLUB, lid=.9) if x < 0 else dict(OONA, lid=.9), x, 2.0, t, lt, yw, "talk", "happy", False, y=-.65, seed=x * 3)
    zz(o, -.9, 2.4, 2.0, t); zz(o, 1.2, 2.4, 2.0, t + 1.3)
    z = lerp(-14, -8.5, p)
    for i, x in enumerate((-4.2, .4, 4.6)): giant(o, x, z - (i % 2) * 3, t, 0, walk=lt * 2.6 + i * 2)
    return big_night(), (lerp(-.8, .8, p), 4.2, 15.5), (0, 3.6, -3)

def run_bang(o, t, lt, p, talk):
    x = lerp(-3.6, .6, p)
    man(o, GRUG, x, 1.2, t, lt, EAST * .75, "run", "angry", talk)
    if talk: noise_marks(o, x, 3.8, 1.2, t)
    tent(o, 2.9, -1.6, "a87648"); tent(o, -2.6, -2.4, "b98a58")
    giant(o, -1.0, -10, t, 0, walk=lt * 2.6)
    return big_night(), (x * .5, 2.6, 11.0), (x * .5, 2.4, 0)

def crowd(o, t, lt, sing=False):
    fire(o, 0, .2, t)
    man(o, OONA, -1.9, 1.0, t, lt, .35, "jump" if (lt + .2) % .8 < .55 else "talk", "happy", sing, seed=4)
    b = .5 + .5 * S(t * 14)
    bone(o, -2.75 + .2 * b, 2.55, 1.7, .5 + .4 * b); bone(o, -1.05 - .2 * b, 2.55, 1.7, -.5 - .4 * b)
    man(o, GRUG, .2, 1.4, t, lt, 0, "jump" if lt % .9 < .55 else "wave", "happy", sing)
    n0 = len(o)
    world.person(o, 0, 0, -.3, t, "scared", NOCLUB, "wave", True, 0, 9)       # the baby
    for bx in o[n0:]:
        for j in range(6): bx[j] *= .5
        bx[0] += 1.9; bx[2] += 1.5
        if bx[19] > 0: bx[19] *= .5
    man(o, NOCLUB, 3.0, .4, t, lt, -.55, "wave", "happy", True, seed=7)
    for x, y in ((-2.0, 3.9), (.2, 4.4), (2.7, 3.7)): noise_marks(o, x, y, .8, t, x)

def loud(o, t, lt, p, talk):
    crowd(o, t, lt, True)
    return camp_set(), (lerp(-1.6, 1.4, p), 3.0, lerp(10.5, 12.0, p)), (0, 2.1, 0)

def around(o, t, lt, p, talk):
    crowd(o, t, lt, True)
    tent(o, -3.6, -1.8, "b98a58"); tent(o, 3.7, -2.2, "a87648")
    for i, x0 in enumerate((-3.4, 3.4)):
        k = -1 if x0 < 0 else 1
        z = lerp(-11, -1.5, p)
        x = x0 + k * 3.6 * ease(p * 1.4)
        giant(o, x, z - i * 1.2, t, k * .5 * ease(p * 2), walk=lt * 2.8 + i * 2)
    return big_night(), (0, lerp(5.5, 7.0, p), 17.0), (0, 3.2, -2)

def sing(o, t, lt, p, talk):
    man(o, NOCLUB, -.9, .5, t, lt, .35, "wave", "happy", True)
    steve(o, 1.0, 0, 1.0, .9)
    for k in (-1, 1): Node(o).box((1.0 + k * .42, .55, 1.2), (.18, .4, .3), "e8425a", r=.08)   # earmuffs
    Node(o).box((1.0, .95, 1.1), (.95, .09, .12), "2a1a12", r=.03)
    for i in range(5):
        q = (t * .7 + i / 5) % 1
        n = Node(o, (-.3 + q * 2.0, 3.0 + q * 1.3 + .2 * S(q * 9), .6))
        n.ball((0, 0, 0), (.24, .19, .08), ("ffd818", "ff9ad0", "58d8ff")[i % 3], glow=1.2)
        n.box((.11, .24, 0), (.05, .46, .05), ("ffd818", "ff9ad0", "58d8ff")[i % 3], r=.01, glow=1.2)
    giant(o, 4.0, -9, t)
    return film.meadow(True), (lerp(-.5, .5, p), 2.6, lerp(9.6, 11.5, p)), (.2, 2.2, -.5)

def still(o, t, lt, p, talk):
    man(o, GRUG, 0, 0, t * .02, 0, .1, "talk", "scared", False)
    for i in range(3):
        a = t * 1.2 + i * 2.1
        n = Node(o, (S(a) * 2.2, 2.6 + .3 * S(t * 3 + i), math.cos(a) * 1.0 + .4))
        n.ball((0, 0, 0), (.14, .14, .2), "ffd23f", glow=1.05)
        for k in (-1, 1): n.ball((k * .1, .08, 0), (.16, .08, .06), "e8f4ff", glow=1.1)
    return film.meadow(), (lerp(-1.0, .8, p), 2.4, lerp(8.8, 7.6, p)), (0, 1.9, 0)

def hiker(o, t, lt, p, talk):
    x = lerp(-2.4, .4, p)
    man(o, GUY, x, .9, t, lt, EAST * .7, "walk", "happy", True)
    noise_marks(o, x + .5, 3.7, .9, t)
    n = Node(o, (x + .2, 0, .5)); n.box((-.45, 1.55, 0), (.55, .85, .5), "e8425a", r=.18)     # backpack
    b = Node(o, (3.1, 0, -1.6), rot(-.3))
    b.box((0, 1.15, 0), (1.7, 1.6, 1.4), "6a4128", r=.6); b.box((0, 2.35, .3), (1.2, 1.05, 1.0), "7a4a2c", r=.45)
    for k in (-1, 1):
        b.ball((k * .45, 2.95, .25), (.4, .4, .25), "6a4128"); b.ball((k * .24, 2.55, .81), (.13, .15, .06), "17110e", glow=.6)
        b.box((k * .45, .3, .25), (.55, .6, .7), "553724", r=.22)
    b.box((0, 2.15, .85), (.55, .4, .3), "c89a70", r=.14); b.ball((0, 2.27, 1.02), (.2, .14, .1), "2a1a12")
    return film.meadow(), (0, 3.0, 11.0), (.3, 1.9, 0)

def hi(o, t, lt, p, talk):
    in_bed(o, t, lt, "happy"); coat(o, .9, -2.3)
    if p > .65:                                       # the coat blinks back
        for k in (-1, 1): Node(o).ball((.9 + k * .15, 3.32, -1.87), (.13, .09, .03), "fff4c8", glow=1.2)
    return bedroom(True), (lerp(-.5, .1, p), 2.7, lerp(9.2, 7.8, p)), (-.3, 2.1, -1.9)

SCENES = [wake, lights, too, walking, rule, remember, sneak, shadow, shout, stops, moves, face, heading,
          run_bang, loud, around, sing, still, hiker, hi]
lines = [l.split(". ", 1)[1] for l in open("scripts/grug-tall-ones.md", encoding="utf-8").read()
         .split("## Fact and story")[0].splitlines() if l[:1].isdigit()]
assert len(lines) == len(SCENES) == 20, len(lines)
film.SHOTS = list(zip(SCENES, lines))

# mouths move only for words a character says (the quoted ones)
def own_line(i, t, marks):
    if '"' not in film.SHOTS[i][1]: return False
    flags = [n % 2 == 1 for n, part in enumerate(film.SHOTS[i][1].split('"')) for _ in part.split()]
    return any(q and a <= t <= b + .04 for q, (a, b, _) in zip(flags, marks))

_frame = film.frame_bytes
def frame_bytes(i, k, frames, marks, t0, level=None):
    if not own_line(i, k / FPS, marks): level = 0.0
    elif level is None: level = .6 if (k // 3) % 2 else .2
    return _frame(i, k, frames, marks, t0, level)
film.frame_bytes = frame_bytes
film.life = lambda *a: None          # no fireflies: nothing glowing may pass into a character
film.CUTS = ((1.12, 0.0, 0.0), (1.0, .14, .1), (1.2, -.14, 0.0), (1.05, -.14, .05))
film.WIDE = (too, walking, shadow, moves, face, heading, around, hiker)

# ---------- extra hold on the big moments ----------
HOLD = {7: .7, 9: .9, 10: .9, 15: 1.0, 19: 1.4}
def voices():
    out = []
    for i, (frames, marks, seg) in enumerate(film.voices()):
        extra = int(HOLD.get(i, 0) * FPS)
        out.append((frames + extra, marks, np.concatenate([seg, np.zeros(extra * SR // FPS, np.float32)])))
    return out

# ---------- original music and effects ----------
def mix(data):
    voice = np.concatenate([d[2] for d in data])
    voice *= .8 / max(np.percentile(np.abs(voice), 99.7), 1e-6)
    n, g = len(voice), np.random.default_rng(5)
    music, fx = np.zeros(n, np.float32), np.zeros(n, np.float32)
    def add(buf, t, sig, vol):
        i = int(t * SR); sig = sig[:max(0, n - i)]; buf[i:i + len(sig)] += sig * vol
    def x(d): return np.arange(int(d * SR)) / SR
    def kick(f, d=.4):
        a = x(d); return np.sin(2 * np.pi * (f * a + f * .6 * (1 - np.exp(-a * 30)) / 30)) * np.exp(-a * 9)
    def hiss(d, k): a = x(d); return g.standard_normal(len(a)) * np.exp(-a * k)
    def note(f, d=.3, k=9): a = x(d); return (np.sin(2 * np.pi * f * a) + .3 * np.sin(4 * np.pi * f * a)) * np.exp(-a * k) * np.minimum(1, a / .008)
    def thoom(): return kick(42, .9) + np.convolve(hiss(.9, 6), np.ones(60) / 60, "same") * 1.6
    s = np.cumsum([0] + [d[0] / FPS for d in data])
    t, k = 0.0, 0
    while t < n / SR - .3:
        i = int(np.searchsorted(s, t, "right") - 1)
        if i < 2 or 17 <= i and i != 18 or 7 <= i <= 11:        # hushed: low slow notes
            if k % 4 == 0: add(music, t, note((147, 139, 131, 139)[k // 4 % 4], 1.1, 3), .28)
        elif i in (13, 14, 15):                                  # the racket
            add(music, t, kick(70 if k % 2 == 0 else 120, .25), .5); add(music, t, hiss(.08, 40), .12)
            add(music, t, note((392, 440, 523, 587, 659, 587, 523, 440)[k % 8]), .2)
        else:                                                    # sneaky walk
            if k % 4 == 0: add(music, t, kick(75), .35)
            add(music, t, hiss(.04, 100), .04)
            m = (330, 0, 392, 0, 440, 392, 330, 0, 294, 0, 330, 0, 247, 0, 0, 0)[k % 16]
            if m: add(music, t, note(m, .22, 14), .2)
        t += .27; k += 1
    for i in (3, 12):                                            # giants walking
        t = s[i] + .3
        while t < s[i + 1] - .2: add(fx, t, thoom(), .45); t += math.pi / 2.6
    add(fx, s[2] + 1.8, thoom(), .5); add(fx, s[7] + .2, note(98, 1.6, 2), .5)
    add(fx, s[9] + .05, note(880, .5, 6), .15); add(fx, s[11] - .35, thoom(), .8)
    for t in np.arange(s[15] + .4, s[16] - .3, 1.12): add(fx, t, thoom(), .35)
    for t in np.arange(s[14], s[16], .27): add(fx, t, note(1500, .07, 60), .1)       # bones
    add(fx, s[1] + (s[2] - s[1]) * .4, hiss(.04, 150), .5)                            # light switch
    for i in range(6): add(fx, s[6] + .2 + i * .34, kick(180, .1), .12)               # tiptoes
    add(fx, s[19] + (s[20] - s[19]) * .66, note(1175, .6, 6), .22)
    for i in range(1, len(data)):
        a = x(.16); add(fx, s[i] - .08, g.standard_normal(len(a)) * np.sin(np.pi * a / .16), .04)
    c = np.cumsum(np.insert(np.abs(voice), 0, 0))
    env = (c[np.minimum(np.arange(n) + 1200, n)] - c[np.maximum(np.arange(n) - 1200, 0)]) / 2400
    music *= 1 - .6 * np.clip(env / .05, 0, 1)
    fx *= 1 - .35 * np.clip(env / .05, 0, 1)
    m = np.tanh((voice + music * .55 + fx * .7) * 1.05); m[-SR // 2:] *= np.linspace(1, 0, SR // 2)
    with wave.open("build/tall/mix.wav", "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((m * 30000).astype(np.int16).tobytes())

if __name__ == "__main__":
    subprocess.run("gcc -O3 -march=native -ffast-math -fopenmp render.c -o render -lm", shell=True, check=True)
    os.makedirs("build/tall", exist_ok=True)
    data = voices()
    starts = np.cumsum([0] + [d[0] for d in data])
    print("seconds", starts[-1] / FPS, flush=True)
    ray = film.tracer()
    if sys.argv[1] == "stills":
        import cv2
        at = float(sys.argv[sys.argv.index("--at") + 1]) if "--at" in sys.argv else .6
        sheet = [cv2.resize(film.shot_frame(ray, i, int((d[0] - 1) * at), d[0], d[1], starts[i] / FPS), (270, 480),
                            interpolation=cv2.INTER_AREA) for i, d in enumerate(data)]
        cv2.imwrite("sheet.jpg", cv2.cvtColor(np.vstack([np.hstack(sheet[i:i + 5]) for i in range(0, 20, 5)]), cv2.COLOR_RGB2BGR))
    else:
        mix(data)
        for i, (frames, marks, audio) in enumerate(data):
            out = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p",
                f"build/tall/s{i}.mp4"], stdin=subprocess.PIPE)
            for k in range(frames):
                out.stdin.write(film.shot_frame(ray, i, k, frames, marks, starts[i] / FPS, audio).tobytes())
            out.stdin.close()
            if out.wait(): sys.exit("ffmpeg failed")
            print("shot", i, "done", flush=True)
        open("build/tall/list.txt", "w").write("".join(f"file 's{i}.mp4'\n" for i in range(len(data))))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", "build/tall/list.txt", "-i", "build/tall/mix.wav",
            "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest",
            "-movflags", "+faststart", "tallones.mp4"], check=True)
        print("DONE", flush=True)
