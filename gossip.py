"""Why we love gossip (1 minute). Reuses film.py and newyear.py without changing them.

    python3 gossip.py full            make "gossip.mp4" (needs internet for the voice)
    python3 gossip.py stills --test   test pictures (sheet.jpg)
"""
import math, os, struct, subprocess, sys, wave
import numpy as np
import film, newyear, world
from newyear import walk, camp_fire, meadow, lie, CUR
from world import Node, rot
from film import FPS, H, W, SR, S, GRUG, GUY, man, bits, ease, lerp

SECONDS = 60
FRIEND = dict(world.FRIEND, bend=True)
def mug(hand):
    n = Node(hand.out, hand.pos)
    n.box((0, .1, .18), (.3, .36, .3), "e8425a", r=.08); n.box((0, .29, .18), (.24, .02, .24), "7a4526", r=.01)
DAVE = dict(GUY, hold=mug)
OONA = dict(shirt="d98a2b", pants="a5672c", skin="c8865a", hair="7a2f16", shoes="c8865a", bend=True)
BOK = dict(GRUG, hair="b5762a", pants="7d8a4a", noclub=True)
BUDDY = dict(GRUG, hair="17110e", pants="5f8fc0", noclub=True)

def meat(hand):
    n = Node(hand.out, hand.pos)
    n.ball((0, 0, .25), (.6, .45, .45), "b4452f"); n.box((.36, 0, .25), (.4, .13, .13), "fff4d8", r=.05)

def oona(o, x, z, t, lt, yaw, action="talk", talk=False, mood="happy"):
    man(o, OONA, x, z, t, lt, yaw, action, mood, talk, seed=3)
    n = Node(o, (x, 0, z), rot(yaw))
    for k in (-1, 1): n.box((k * .43, 1.95, -.12), (.2, .9, .42), OONA["hair"], r=.09)
    n.ball((0, 3.0, -.05), (.4, .34, .4), OONA["hair"]); n.ball((0, 2.82, .25), (.16, .16, .16), "ffd23f")

def pig(o, x, z, t, heading=-math.pi / 2, run=0.0):
    root = Node(o, (x, abs(S(t * 9)) * .08 * run, z), rot(heading))
    b, dk = "8a5a4a", "3a241c"
    root.box((0, 1.05, 0), (1.5, 1.35, 2.3), b, r=.6)
    for lx, lz in ((-.45, .7), (.45, .7), (-.45, -.7), (.45, -.7)):
        root.joint((lx, .6, lz), pitch=.6 * run * S(t * 14 + lx * 3 + lz * 4)).box((0, -.3, 0), (.34, .62, .34), dk, r=.1)
    root.box((0, 1.15, 1.3), (1.1, 1.0, .8), b, r=.35)
    root.box((0, .98, 1.78), (.62, .46, .26), "d98a7a", r=.16)
    for k in (-1, 1):
        root.ball((k * .14, .98, 1.93), (.1, .14, .05), dk)
        root.ball((k * .3, 1.42, 1.7), (.17, .17, .06), "ffe733", glow=1.05)
        root.ball((k * .31, 1.41, 1.74), (.07, .08, .03), "101010")
        root.box((k * .42, .9, 1.78), (.11, .42, .11), "fff4d8", r=.05, roll=-k * .55)
        root.box((k * .45, 1.8, 1.2), (.3, .45, .16), dk, r=.08, roll=-k * .4)
    for i in range(6): root.box((0, 1.78, .7 - i * .3), (.12, .28, .18), dk, r=.04, pitch=-.3)

def monkey(o, x, y, z, yaw, t, reach=0.0, grumpy=False, seed=0):
    root = Node(o, (x, y, z), rot(yaw))
    fur, face = "7a5236" if not grumpy else "6a6a72", "e8bc92"
    root.box((0, .75, 0), (.8, .95, .6), fur, r=.28)
    for k in (-1, 1):
        root.box((k * .3, .25, .3), (.28, .28, .75), fur, r=.12)
        sw = reach * (1.35 + .25 * S(t * 11 + k * 2 + seed)) if k > 0 else .2
        a = root.joint((k * .5, 1.05, 0), pitch=-sw)
        a.box((0, -.38, 0), (.22, .8, .24), fur, r=.1); a.box((0, -.8, 0), (.26, .2, .28), face, r=.08)
    h = root.joint((0, 1.6, .05), yaw=.15 * S(t * 2 + seed), roll=.06 * S(t * 1.4 + seed))
    h.box((0, 0, 0), (.82, .72, .66), fur, r=.3); h.box((0, -.06, .3), (.6, .5, .12), face, r=.18)
    for k in (-1, 1):
        h.ball((k * .47, .08, 0), (.3, .34, .14), face)
        h.ball((k * .14, .05, .37), (.12, .14 if not grumpy else .08, .05), "17110e", glow=.6)
        h.box((k * .15, .2, .38), (.24, .06, .04), "3a2416", r=.02, roll=k * (.45 if grumpy else -.08))
    h.box((0, -.2, .38), (.24, .05, .03), "3a1410", r=.02)
    tl = root.joint((0, .4, -.35), pitch=-.5 + .25 * S(t * 3 + seed))
    tl.box((0, 0, -.45), (.14, .14, .95), fur, r=.06)

def zzz(o, x, y, lt):
    for i in range(3):
        q = (lt * .55 + i / 3) % 1; d = .14 + q * .2
        for dy, w, h, r in ((.5, 1, .22, 0), (0, .22, 1.2, -.75), (-.5, 1, .22, 0)):
            Node(o).box((x + q * .7, y + q * 1.3 + dy * d, .5), (d * w, d * h, .05), "e8f2ff", r=.01, glow=1.15, roll=r)

def sleeper(o, x, z, t, lt):
    n = Node(o)
    newyear.fur(o, x, z)
    first = len(o)
    man(o, dict(BOK, lid=1.0), x, z, t, 0, 0, "talk", "happy", False)
    lie(o, first, x, z)
    zzz(o, x - 1.4, 1.7, lt)

def tree(o, x, z):
    n = Node(o)
    n.box((x, 1.6, z), (.55, 3.2, .55), "6a4128", r=.2)
    for dx, dy, d in ((0, 3.8, 2.6), (-1, 3.2, 1.6), (1, 3.3, 1.7)):
        n.ball((x + dx, dy, z), (d, d * .85, d), "3fae4a")

def phone_buzz(o, t, on):
    film.table(o, 1.5, .7)
    film.phone(o, 1.5 + (.06 * S(t * 60) if on else 0), .99, .7, t, flat=True, lit=on)

# ---------- shots ----------
def lean(o, t, lt, p, talk):
    fx = lerp(1.4, .9, ease(p * 1.8))
    man(o, DAVE, -.7, .2, t, lt, .5, "talk", "happy", False)
    man(o, FRIEND, fx, .1, t, lt, -.6, "point" if p < .4 else "talk", "happy", talk, y=-.2)
    return world.bedroom(), (lerp(.8, -.1, p), 2.6, lerp(8.4, 5.8, ease(p))), (0, 1.9, 0)

def tea(o, t, lt, p, talk):
    man(o, DAVE, -.5, .2, t, lt, .45, "talk", "happy", False)
    man(o, FRIEND, 1.0, -.4, t, lt, -.6, "talk", "happy", False, y=-.2)
    phone_buzz(o, t, .55 < p < .85)
    return world.bedroom(), (lerp(-.6, .6, p), 2.9, lerp(8.6, 7.2, p)), (.2, 1.6, 0)

def knows(o, t, lt, p, talk):
    man(o, GRUG, -.2, .3, t, lt, .25, "point", "happy", False)
    camp_fire(o, 1.6, -.3, t)
    bits(o, lt, -.2, 3.4, 0, ["ffd818", "ff7ab0"], 20, power=.6)
    return world.forest(), (lerp(-1, .2, p), 2.5, lerp(8.6, 6.4, ease(p))), (0, 1.8, 0)

def fireside(o, t, lt, p, talk, gx=-1.1, ox=1.2, gact="talk", oact="talk", gtalk=False, otalk=False, mood="happy"):
    man(o, GRUG, gx, .2, t, lt, .6, gact, mood, gtalk)
    oona(o, ox, .2, t, lt, -.6, oact, otalk)
    film.fire(o, .1, 1.5, t)

def oona_leans(o, t, lt, p, talk):
    fireside(o, t, lt, p, talk, ox=lerp(1.6, .7, ease(p * 2)), oact="point", otalk=talk)
    return world.forest(), (lerp(1.0, -.2, p), 2.6, lerp(8.8, 6.8, p)), (.1, 1.8, 0)

def needs(o, t, lt, p, talk):
    fireside(o, t, lt, p, talk, gx=lerp(-1.3, -.45, ease((p - .4) / .3)), gact="think" if p < .45 else "point")
    newyear.mark(o, -1.5, 2.9, t)
    return world.forest(), (lerp(-.8, 0, p), 2.5, lerp(8.2, 6.2, p)), (-.3, 2.0, 0)

def bok_napping(o, t, lt, p, talk):
    fireside(o, t, lt, p, talk, oact="talk", otalk=talk)
    return world.forest(), (lerp(.9, .2, p), 2.5, lerp(8, 6.2, ease((p - .55) / .1))), (.3, 1.8, 0)

def gasp(o, t, lt, p, talk):
    held = lt < 1.0
    man(o, dict(GRUG, hold=meat) if held else GRUG, -.4, .3, t, lt, .25, "jump", "scared", talk)
    if not held:
        y = lerp(1.7, .75, ease((lt - 1.0) / .35))
        Node(o).ball((.45, y, 1.1), (.6, .45, .45), "b4452f"); Node(o).box((.81, y, 1.1), (.4, .13, .13), "fff4d8", r=.05)
    camp_fire(o, 1.8, -.4, t)
    return world.forest(), (0, 2.4, lerp(8, 4.9, ease(lt / .25))), (0, 2.1, 0)

def nosy(o, t, lt, p, talk):
    tree(o, 2.4, -1.4); sleeper(o, 1.6, -.6, t, lt)
    x, gait = walk(-1.4, .1, min(p / .7, 1))
    man(o, dict(GRUG, gait=gait), x, 1.0, t, lt, math.pi / 2 if p < .7 else .2, "walk" if p < .7 else "think", "happy", False)
    man(o, BUDDY, x - 1.0, .7, t, lt, math.pi / 2 if p < .7 else .5, "walk" if p < .7 else "talk", "happy", False, seed=4)
    return meadow(), (lerp(-.8, .4, p), 3.0, 11.5), (0, 1.5, 0)

def big_pig(o, t, lt, p, talk):
    tree(o, -3.4, -2)
    pig(o, lerp(6, 1.3, ease(p * 1.6)), .2, t, -1.0, run=1.0 if p < .6 else 0)
    man(o, GRUG, -1.7, .6, t, lt, 1.0, "talk", "scared", False)
    return meadow(), (lerp(1.2, -.4, p), 2.6, lerp(10.5, 8.6, p)), (0, 1.6, 0)

def new_buddy(o, t, lt, p, talk):
    tree(o, -3.0, -1.6); sleeper(o, -1.4, -1.0, t, lt)
    x, gait = walk(-.6, 1.4, p)
    man(o, dict(GRUG, gait=gait), x, .9, t, lt, math.pi / 2, "walk", "happy", False)
    man(o, dict(BUDDY, gait=gait), x - 1.3, .5, t, lt, math.pi / 2, "walk", "happy", False, seed=4)
    return meadow(), (lerp(-.8, .8, p), 3.0, 10.4), (0, 1.5, 0)

def bok_stays(o, t, lt, p, talk):
    tree(o, 1.0, -1.2); sleeper(o, -.2, 0, t, lt)
    return meadow(), (lerp(-1.4, .6, p), 2.8, lerp(9.6, 7.6, p)), (-.2, 1.5, 0)

def dinner(o, t, lt, p, talk):
    x, gait = walk(2.8, .1, min(p / .7, 1))
    man(o, dict(GRUG, gait=gait, hold=meat), x, .5, t, lt, -math.pi / 2 if p < .7 else -.2, "walk" if p < .7 else "talk", "happy", False)
    if p > .7: bits(o, lt % 1.4, x, 3.2, .4, ["ffd818", "ff7ab0", "4ad66d"], 26)
    return meadow(), (lerp(-.8, .2, p), 2.8, lerp(9.8, 8, p)), (-.2, 1.7, 0)

def chat(o, t, lt, talk, leadact="talk"):
    man(o, GUY, -1.3, .1, t, lt, .55, leadact, "happy", False)
    man(o, FRIEND, 0, -.5, t, lt, 0, "talk", "happy", False, seed=4)
    man(o, dict(FRIEND, shirt="1fb5a8", hair="2b2b30", skin="b9784e"), 1.3, .1, t, lt, -.55,
        "wave" if (lt % 2) > 1.3 else "talk", "happy", False, seed=7)

def heres_thing(o, t, lt, p, talk):
    chat(o, t, lt, talk, "point")
    return world.street(False), (lerp(-1.4, -.2, p), 2.7, lerp(9.6, 8, p)), (0, 1.8, 0)

def absent(o, t, lt, p, talk):
    chat(o, t, lt, talk)
    n = Node(o, (1.9, 0, -1.6))                      # someone who is not there
    for i in range(14):
        a = i / 14 * math.tau + t
        n.ball((.55 * math.cos(a), 1.5 + 1.2 * S(a), 0), (.13, .13, .13), "ffffff", glow=1.15)
    newyear.mark(o, 1.9, 2.0, t)
    return world.street(False), (lerp(-.4, .9, p), 2.8, lerp(9.8, 8.8, p)), (.5, 1.8, 0)

def pies(o, t, lt, p, talk):
    chat(o, t, lt, talk)
    for i, (share, col) in enumerate(((.09, "1f9e4a"), (.75, "4a3f9e"), (.15, "d6322e"))):
        h = max(.05, share * 2.6 * ease(p * 2.2))        # to the study's shares
        Node(o).box((-.9 + i * .9, 3.4 + h / 2, -.4), (.55, h, .3), col, r=.08)
    return world.street(False), (lerp(.5, -.5, p), 3.0, lerp(10.6, 9.6, p)), (0, 2.4, 0)

def sam(o, t, lt, p, talk):
    man(o, FRIEND, -.8, .2, t, lt, .4, "talk", "happy", False)
    x, gait = walk(3.4, .9, min(p / .7, 1))
    n = Node(o)
    n.box((2.2, 1.5, -1.4), (3.2, 2.4, 1.1), "ffd23f", r=.3)
    for dx in (-.9, 0, .9): n.box((2.2 + dx, 1.9, -.83), (.7, .8, .04), "8fc4ee", r=.05)
    for dx in (-1.0, 1.0): n.ball((2.2 + dx, .4, -.8), (.75, .75, .3), "23252e")
    man(o, dict(GUY, gait=gait, shirt="c46bff"), x, .6, t, lt, -math.pi / 2 if p < .7 else .1,
        "walk" if p < .7 else "wave", "happy", False, seed=5)
    return world.street(False), (lerp(.6, -.2, p), 2.7, 9.6), (.3, 1.7, 0)

def dunbar(o, t, lt, p, talk):
    monkey(o, -.8, 0, 0, .4, t, 0)
    monkey(o, 1.0, 0, -.2, -.6, t, 0, seed=3)
    bits(o, lt, 0, 3.2, 0, ["ffd818", "58d8ff"], 18, power=.6)
    return world.forest(), (lerp(1.2, -.4, p), 2.3, lerp(8.6, 6.6, p)), (0, 1.3, 0)

def groom(o, t, lt, p, talk):
    if p < .68:
        monkey(o, -.55, 0, .5, 1.5, t, 1.0)
        monkey(o, .65, 0, .3, .3, t, 0, seed=3)
        for i in range(4):
            q = (t * 1.7 + i / 4) % 1
            Node(o).ball((.45 + .5 * S(i * 3) * q, 2.0 + q - 1.6 * q * q, .9), (.07, .07, .07), "d8ff7a", glow=1.1)
        return world.forest(), (lerp(-.6, .6, p), 2.2, lerp(7.2, 6.0, p)), (0, 1.3, 0)
    man(o, GRUG, -.8, .4, t, lt, .6, "talk", "happy", False)
    oona(o, .9, .4, t, lt, -.6)
    return world.forest(), (.4, 2.6, 7.4), (0, 1.7, 0)

def boss(o, t, lt, p, talk):
    monkey(o, .8, 0, .2, -.35, t, 0, grumpy=True)
    man(o, GRUG, -1.1, .2, t, lt, .9, "point", "scared" if p > .65 else "happy", False)
    Node(o).ball((.35 + .1 * S(t * 9), 2.35 + ease((p - .5) * 3) * .8, .75), (.13, .09, .11), "58c83a", glow=1.1)
    return world.forest(), (lerp(.6, -.5, p), 2.4, lerp(7.8, 6.6, p)), (0, 1.6, 0)

def try_this(o, t, lt, p, talk):
    man(o, GUY, -.4, .2, t, lt, .3, "point" if p < .6 else "talk", "happy", False)
    newyear.mark(o, 1.1, 2.4, t)
    return world.street(False), (lerp(-1, .4, p), 2.6, lerp(8.6, 7.0, p)), (0, 1.9, 0)

def walk_in(o, t, lt, p, talk):
    x, gait = walk(3.6, 1.3, min(p / .5, 1))
    man(o, GUY, -1.4, .1, t, lt, .6, "talk", "happy", False)
    man(o, FRIEND, -.1, -.3, t, lt, .2, "talk", "happy", False, seed=4)
    man(o, dict(FRIEND, shirt="1fb5a8", gait=gait), x, .4, t, lt, -math.pi / 2 if p < .5 else -.4,
        "walk" if p < .5 else "wave", "happy", False, seed=7)
    return world.street(False), (lerp(-.5, .5, p), 2.8, 10.0), (0, 1.7, 0)

def bok_walks_in(o, t, lt, p, talk):
    fireside(o, t, lt, p, talk, mood="happy" if p < .55 else "scared")
    x, gait = walk(-4.2, -2.3, ease((p - .35) / .4))
    if p > .35: man(o, dict(BOK, gait=gait), x, -.9, t, lt, math.pi / 2 if p < .75 else .5, "walk" if p < .75 else "talk", "happy", False, seed=6)
    return world.forest(), (lerp(.6, -.6, p), 2.8, 9.2), (-.4, 1.8, 0)

def just_saying(o, t, lt, p, talk):
    man(o, GRUG, -.5, .5, t, lt, .2, "talk", "scared" if p < .4 else "happy", talk)
    man(o, BOK, 1.0, -.2, t, lt, -.4, "talk", "happy", False, seed=6)
    camp_fire(o, -2.0, -.2, t)
    return world.forest(), (lerp(-.6, .4, p), 2.5, lerp(7.8, 6.6, p)), (.2, 1.8, 0)

def proud(o, t, lt, p, talk):
    if p < .55:
        man(o, BOK, 0, .2, t, lt, .2, "jump" if lt % .9 < .55 else "wave", "happy", False)
        bits(o, lt % 1.5, 0, 3.4, 0, ["ffd818", "ff7ab0", "58d8ff"])
    else:
        sleeper(o, 0, .2, t, lt)
    camp_fire(o, 2.0, -.6, t)
    return world.forest(), (lerp(1, -.2, p), 2.6, lerp(7.6, 9.0, p)), (0, 1.5, 0)

film.SHOTS = [
 (lean, 'Your friend leans in. "Okay. Don\'t tell anyone." Suddenly, you\'re all ears.'),
 (oona_leans, 'One night, Oona leans over. "You hear about Bok?"'),
 (bok_napping, '"Bok say he went hunting. Bok was napping."'),
 (gasp, '"NAPPING?"'),
 (big_pig, "Grug's meant to hunt with Bok. And there's a very big pig out there."),
 (new_buddy, "So Grug brings a different buddy."),
 (dinner, "He gets home with dinner. In one piece."),
 (absent, "In one big study, gossip just meant talking about someone who isn't there."),
 (pies, "Most of it was pretty neutral."),
 (groom, "One scientist, Robin Dunbar, has an idea. Monkeys bond by picking through fur. Maybe we do that by talking."),
 (boss, "It's still just an idea."),
 (try_this, "So before you share, ask: would I say it if they walked in?"),
 (walk_in, "If not, maybe skip it. But if a friend's at risk, tell them."),
 (bok_walks_in, "Then Bok walked in."),
 (just_saying, '"Grug was just saying... Bok very good at sleeping."'),
 (proud, "Bok was so proud, he took a nap."),
]
newyear.SPEAKS = (lean, oona_leans, bok_napping, gasp, just_saying)
film.WIDE = tuple(f for f, _ in film.SHOTS)

def mix(data):
    voice = np.concatenate([d[2] for d in data])
    voice *= .8 / max(np.percentile(np.abs(voice), 99.7), 1e-6)
    n, g = len(voice), np.random.default_rng(3)
    music, fx = np.zeros(n, np.float32), np.zeros(n, np.float32)
    def add(buf, t, sig, vol):
        i = int(t * SR); sig = sig[:max(0, n - i)]; buf[i:i + len(sig)] += sig * vol
    def x(d): return np.arange(int(d * SR)) / SR
    def kick(f, d=.4):
        a = x(d); return np.sin(2 * np.pi * (f * a + f * .6 * (1 - np.exp(-a * 30)) / 30)) * np.exp(-a * 9)
    def hiss(d, k): a = x(d); return g.standard_normal(len(a)) * np.exp(-a * k)
    def note(f, d=.3): a = x(d); return (np.sin(2 * np.pi * f * a) + .3 * np.sin(4 * np.pi * f * a)) * np.exp(-a * 9)
    starts = np.cumsum([0] + [d[0] / FPS for d in data])
    at = {f.__name__: starts[i] for i, (f, _) in enumerate(film.SHOTS)}
    mel = [440, 0, 523, 0, 659, 587, 0, 523, 494, 0, 392, 0, 440, 523, 587, 0]
    t, k = 0.0, 0
    while t < n / SR - .3:
        if not at["gasp"] <= t < at["gasp"] + 1.2:       # the beat stops for the gasp
            if k % 8 in (0, 3, 4): add(music, t, kick(64 if k % 8 == 0 else 86), .5)
            if k % 8 in (2, 6): add(music, t, hiss(.12, 35), .13)
            add(music, t, hiss(.05, 90), .06 if k % 2 else .03)
            if mel[k % 16]: add(music, t, note(mel[k % 16]), .14)
            if k % 4 == 0: add(music, t, note(110 if k % 8 == 0 else 98, .5), .28)
        t += .27; k += 1
    add(fx, at["gasp"], kick(48, 1.0), .8)
    for i in range(2):                                  # Bok snores at the end
        a = x(.9); add(fx, n / SR - 2.6 + i * 1.2, (np.sin(2 * np.pi * 70 * a) + .4 * g.standard_normal(len(a))) * np.sin(np.pi * a / .9) * (.6 + .4 * np.sin(2 * np.pi * 24 * a)), .3)
    a = x(1.0); add(fx, at["big_pig"] + 1.4, np.sin(2 * np.pi * 90 * a + 4 * np.sin(2 * np.pi * 31 * a)) * np.sin(np.pi * a), .35)
    for name in ("dinner", "proud", "pies"):
        for i, f in enumerate((523, 659, 784, 1047)): add(fx, at[name] + .4 + i * .09, note(f, .5), .2)
    for s in starts[1:-1]:
        a = x(.16); add(fx, s - .08, g.standard_normal(len(a)) * np.sin(np.pi * a / .16), .045)
    c = np.cumsum(np.insert(np.abs(voice), 0, 0))
    env = (c[np.minimum(np.arange(n) + 1200, n)] - c[np.maximum(np.arange(n) - 1200, 0)]) / 2400
    music *= 1 - .6 * np.clip(env / .05, 0, 1)
    m = np.tanh((voice + music * .5 + fx * .7) * 1.05); m[-SR:] *= np.linspace(1, 0, SR)
    with wave.open("build/go/mix.wav", "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((m * 30000).astype(np.int16).tobytes())

EYES = (world.rgb("ffffff"), world.rgb("17110e"))

def blocky(data):
    """The same boxes as before, drawn with flat faces (the Count the Berries style); eyes stay round."""
    n = struct.unpack_from("i", data)[0]
    c = struct.unpack_from("16f", data, 4)
    boxes = np.frombuffer(data, np.float32, offset=68).reshape(n, 21)
    out = []
    def put(p, m, size, col, e, fl):
        out.append([v for i in range(3) for v in (*(m[i] * size), p[i])] + [*col, e, fl])
    for b in boxes:
        p, h, m, col, glow, r = b[0:3], b[3:6], b[6:15].reshape(3, 3), b[15:18] * 255, b[18], b[19]
        e, fl = float(glow > .5), float(h.max() < 3)
        eye = r < 0 and h[2] < .045 and h[1] > .4 * h[0] and h[0] < .15 and any(np.allclose(b[15:18], x, atol=.01) for x in EYES)
        if h[0] > 20 and h[2] > 20:                       # ground: tiles with a little colour jitter
            g = np.random.default_rng(5)
            put(p - (0, .06, 0), m, 2 * h, col, 0, 0)
            for x in range(-14, 15):
                for z in range(-18, 10):
                    put((x, p[1] + h[1] - .06 + g.uniform(-.015, .015), z), m, np.array((1, .14, 1)), col + g.uniform(-9, 9), 0, 0)
        elif eye:
            for k in range(8):
                put(p, m @ rot(roll=k * math.pi / 8), np.array((2 * h[0] * math.cos(math.pi / 16),
                    2 * h[0] * math.sin(math.pi / 16), 2 * h[2] * (1 + k * .04))), col, 1, 0)
        else:
            put(p, m, 2 * h * (.86 if r < 0 else 1), col, e, fl)
    light = min(1.0, max(.68, c[15] + .42))
    head = [*c[0:6], 50.0, len(out), *(v * 255 for v in c[7:10]), *(v * 255 for v in c[10:13]), light, 0]
    return np.asarray(head, np.float32).tobytes() + np.asarray(out, np.float32).tobytes()

def shot_frame(ray, i, k, frames, marks, t0, audio=None):
    level = None
    if audio is not None and np.abs(audio).max() > 0:
        a = audio[k * SR // FPS:(k + 1) * SR // FPS]
        level = float(min(1, np.sqrt(np.mean(a ** 2)) / .18)) if len(a) else 0.0
    ray.stdin.write(blocky(film.frame_bytes(i, k, frames, marks, t0, level))); ray.stdin.flush()
    img = film.glow(np.frombuffer(ray.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3))
    said = [(a, w) for a, _, w in marks if a <= k / FPS]
    if said: film.caption(img, said[-1][1], k / FPS - said[-1][0])
    return img

def timed():
    """Voices, with the spare time shared between the shots so the film is SECONDS long."""
    for rate in (5, 10, 15, 20):                  # talk faster only if it would not fit
        film.mv["ENERGY"] = (rate, 2, 4)
        data = film.voices()
        if sum(d[0] for d in data) <= SECONDS * FPS: break
    spare = SECONDS * FPS - sum(d[0] for d in data)
    print("speech and gaps", (SECONDS * FPS - spare) / FPS, "seconds", flush=True)
    if spare < 0:
        print("WARNING: longer than", SECONDS, "seconds by", -spare / FPS); return data
    each, extra = divmod(spare, len(data))
    out = []
    for i, (frames, marks, audio) in enumerate(data):
        add = each + (i < extra)
        out.append((frames + add, marks, np.concatenate([audio, np.zeros(add * SR // FPS, np.float32)])))
    return out

if __name__ == "__main__":
    subprocess.run("gcc -O3 -march=native -ffast-math blocks.c -o blocks -lm -lpthread", shell=True, check=True)
    os.makedirs("build/go", exist_ok=True)
    data = timed()
    starts = np.cumsum([0] + [d[0] for d in data])
    print("seconds", starts[-1] / FPS, flush=True)
    ray = subprocess.Popen(["./blocks"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    if sys.argv[1] == "stills":
        import cv2, time
        at = float(sys.argv[sys.argv.index("--at") + 1]) if "--at" in sys.argv else .6
        t0 = time.time()
        sheet = [cv2.resize(shot_frame(ray, i, int(d[0] * at), d[0], d[1], starts[i] / FPS), (270, 480),
                            interpolation=cv2.INTER_AREA) for i, d in enumerate(data)]
        print("per frame", (time.time() - t0) / len(sheet))
        cv2.imwrite("sheet.jpg", cv2.cvtColor(np.vstack([np.hstack(sheet[i:i + 8]) for i in range(0, len(sheet), 8)]), cv2.COLOR_RGB2BGR))
    else:
        mix(data)
        for i, (frames, marks, audio) in enumerate(data):
            out = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
                f"build/go/s{i}.mp4"], stdin=subprocess.PIPE)
            for k in range(frames):
                out.stdin.write(shot_frame(ray, i, k, frames, marks, starts[i] / FPS, audio).tobytes())
            out.stdin.close()
            if out.wait(): sys.exit("ffmpeg failed")
            print("shot", i, "done", flush=True)
        open("build/go/list.txt", "w").write("".join(f"file 's{i}.mp4'\n" for i in range(len(data))))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", "build/go/list.txt", "-i", "build/go/mix.wav",
            "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", "gossip.mp4"], check=True)
        print("DONE", flush=True)
