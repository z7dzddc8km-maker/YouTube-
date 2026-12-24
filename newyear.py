"""Video 2: why New Year's resolutions can slip. Reuses film.py without changing it.

    python3 newyear.py full            make "newyear.mp4" (needs internet for the voice)
    python3 newyear.py stills --test   test pictures (sheet.jpg)
"""
import math, os, subprocess, sys, wave
import numpy as np
import film, world
from world import Node, rgb
from film import FPS, H, W, SR, S, GRUG, GUY, man, fire, bush, bits, table, ease, lerp

def walk(x0, x1, k, amp=.55):
    """Position plus a leg phase that follows the distance, so feet do not slide."""
    x = x0 + (x1 - x0) * k
    return x, math.tau * abs(x - x0) / (4 * .86 * math.sin(amp))

def mountain(o, x=4.5, z=-14):
    n = Node(o)
    for i in range(9):
        w = 10 - i * 1.05
        n.box((x, .5 + i * .85, z), (w, .9, w * .5), "6f7fa8" if i < 6 else "f4f8ff", r=.3)

def meadow():
    scene = film.meadow()
    for b in scene[0]:                                   # leaves sway
        if b[19] < 0 and b[18] == 0 and b[1] > 1.5: b[0] += .06 * S(CUR["t"] * 1.8 + b[2])
    return scene

def lamp(o, x, y, z, col="ff9a30"):
    Node(o).ball((x, y, z), (.2, .2, .2), col, glow=1.28)

def camp_fire(o, x, z, t):
    fire(o, x, z, t); lamp(o, x, .5, z)

def rock(o, x, z):
    n = Node(o)
    n.box((x, .7, z), (1.7, 1.4, 1.2), "8d93a6", r=.55)
    n.box((x + .5, .35, z + .5), (.9, .7, .7), "7a8095", r=.3)

def rain(o, t):
    for i in range(90):
        x, z = (i * 1.37) % 10 - 5, (i * .73) % 6 - 2
        Node(o).box((x, 6 - (t * 9 + i * .41) % 6, z), (.025, .3, .025), "bfe0ff", r=.01, glow=1.02)

def clock(o, x, y, z, t, ringing):
    j = .09 * S(t * 55) if ringing else 0
    n = Node(o, (x + j, y, z))
    n.box((0, 0, 0), (.85, .6, .35), "e8425a", r=.16)
    n.box((0, 0, .19), (.65, .4, .03), "101828", r=.04)
    def seg(x0, code):                                   # seven-segment digit
        where = dict(a=(0, .12, .09, .025), g=(0, 0, .09, .025), d=(0, -.12, .09, .025), f=(-.05, .06, .025, .1),
                     b=(.05, .06, .025, .1), e=(-.05, -.06, .025, .1), c=(.05, -.06, .025, .1))
        for c in code:
            dx, dy, w, h = where[c]
            n.box((x0 + dx, dy, .22), (w, h, .02), "7dffb0", r=.005, glow=1.15)
    seg(-.2, "afgedc"); seg(.03, "abcdef"); seg(.19, "abcdef")
    for dy in (-.05, .05): n.box((-.085, dy, .22), (.03, .03, .02), "7dffb0", r=.005, glow=1.15)
    for k in (-1, 1): n.ball((k * .3, .42, 0), (.26, .26, .2), "ffd23f", glow=1.05 if ringing else 0)

def dumbbell(hand):
    p = hand.pos
    n = Node(hand.out, p)
    n.box((0, 0, .12), (.62, .09, .09), "c8ccd8", r=.03)
    for k in (-1, 1): n.box((k * .32, 0, .12), (.16, .34, .34), "23252e", r=.08)

def arrows(o, k, x0=.35):
    for x in (x0, x0 + .75):
        y = .3 + 1.2 * ease(k)
        n = Node(o, (x, y, .2))
        n.box((0, 0, 0), (.24, .8, .2), "4ad66d", r=.06, glow=1.08)
        for side in (-1, 1): n.box((side * .18, .34, 0), (.22, .52, .2), "4ad66d", r=.06, glow=1.08, roll=side * .75)

def mark(o, x, y, t, col="ffd23f"):                      # big question mark
    y += .12 * S(t * 4)
    for dx, dy in ((-.25, .5), (0, .66), (.25, .5), (.2, .25), (0, .08), (0, -.12), (0, -.55)):
        Node(o).box((x + dx, y + dy, .3), (.24, .24, .24), col, r=.07, glow=1.1)

def pages(o, x, y, z, lt):                               # calendar pages flying off
    Node(o).box((x, y, z), (1.2, 1.3, .12), "d8d4e8", r=.05)
    Node(o).box((x, y * .35, z - .1), (.14, y * .7, .14), "7a4526", r=.05)
    Node(o).box((x, y + .55, z + .08), (1.2, .28, .06), "e8425a", r=.02)
    for i in range(5):
        q = (lt * .9 + i / 5) % 1
        Node(o).box((x + q * 1.9, y - .1 + S(q * 3) * .8, z + .2), (.4 * (1 - q) + .1, .45 * (1 - q) + .1, .03),
                    "cfcbe0", r=.01, roll=q * 4 + i)

# ---------- shots ----------
CUR = {"t": 0.0}

def alarm(o, t, lt, p, talk):
    table(o, 1.15, .5); clock(o, 1.15, 1.25, .5, t, True)
    man(o, dict(GUY, lid=0 if lt > .5 else .7), -.6, 0, t, lt, .35, "wave", "happy", talk)
    return world.bedroom(), (lerp(.8, .2, p), 2.6, lerp(8.6, 7, p)), (.2, 1.8, 0)

def yesterday(o, t, lt, p, talk):
    man(o, dict(GUY, hold=dumbbell), 0, 0, t, lt, .2, "wave", "happy", talk)
    bits(o, lt % 1.8, 0, 3.3, -.3, ["ffd818", "ff5a5a", "58d8ff", "4ad66d"], 40)
    return world.street(True), (lerp(-1, .6, p), 2.6, lerp(8.4, 6.8, p)), (0, 2.0, 0)

def snooze(o, t, lt, p, talk):
    table(o, .9, .5); clock(o, .9, 1.25, .5, t, p < .5)
    man(o, dict(GUY, lid=.75), -.6, .2, t, lt, .6, "point" if p > .3 else "think", "happy", talk)
    return world.bedroom(), (.2, 2.7, lerp(7.6, 6.6, p)), (0, 1.8, 0)

def meet(o, t, lt, p, talk):
    man(o, GRUG, 0, 0, t, lt, .15, "wave", "happy", talk)
    mark(o, -1.3, 2.6, t)
    bits(o, lt, 0, 3.2, 0, ["ffd818", "ff5a5a", "58d8ff"], power=.7)
    return meadow(), (lerp(-1.4, .5, ease(p)), 2.4, lerp(9, 6.6, ease(p))), (0, 1.9, 0)

def spring(o, t, lt, p, talk):
    for i in range(14):                                  # last patches of snow melting
        s = (1 - ease(p * 1.3)) * (.7 + (i % 3) * .3)
        if s > .05: Node(o).ball(((i * 1.9) % 8 - 4, .06, (i * 1.1) % 5 - 2.5), (s, s * .3, s), "f4f8ff")
    bush(o, 2.2, -1, False)
    man(o, GRUG, -.3, 0, t, lt, .2, "jump" if p > .65 else "point", "happy", talk) if p <= .65 else \
        man(o, GRUG, -.3, 0, t, lt * (1 - .65 / p), .2, "jump", "happy", talk)
    if p > .65: bits(o, lt % 1.5, 0, 3.4, 0, ["ffd818", "ff7ab0", "4ad66d"])
    return meadow(), (lerp(1.2, -.6, p), 2.8, 9.0), (0, 1.6, 0)

def vow(o, t, lt, p, talk):
    mountain(o, 3.5, -10)
    man(o, GRUG, -.9, .3, t, lt, .4, "talk" if p < .5 else "point", "happy", talk)
    return meadow(), (lerp(-2.2, -1.2, p), 2.4, lerp(8.2, 9.6, p)), (.3, 2.2, -1)

def research(o, t, lt, p, talk):
    man(o, dict(GUY, hold=dumbbell), -1.1, .3, t, lt, .35, "talk", "happy", talk)
    arrows(o, p * 2)
    return world.bedroom(), (lerp(-.7, .7, p), 2.6, lerp(8.8, 7.8, p)), (0, 1.5, 0)

def catch(o, t, lt, p, talk):
    arrows(o, 1.0)
    mark(o, .8, 3.2, t, "ff5a5a")
    man(o, GUY, -1.1, .3, t, lt, .5, "think", "happy", talk)
    return world.bedroom(), (lerp(.8, -.5, p), 2.7, lerp(8.6, 7.6, p)), (0, 1.9, 0)

def day(n, speed):
    def f(o, t, lt, p, talk):
        amp = 1.0 if speed == "run" else .55
        x, gait = walk(-1.8, 1.8 if n == 1 else (1.0 if n == 2 else -.4), p, amp)
        mountain(o, 6, -13)
        for i in range(n): Node(o).box((-.45 * (n - 1) + .9 * i, 4.6, 0), (.22, .9, .22), "e63e00", r=.06)
        for i in range(n): Node(o).box((-.45 * (n - 1) + .9 * i, 4.6, -.14), (.4, 1.08, .08), "23252e", r=.04)
        man(o, dict(GRUG, gait=gait), x, .4, t, lt, math.pi / 2, speed, "happy" if n < 3 else "angry", talk)
        if n == 3: rain(o, t)
        scene = meadow()
        if n == 3: scene = (scene[0], rgb("66728c"), rgb("a2adc2"), .3, .014, .6)
        return scene, (x * .7, 3.0, 11.0), (x * .7, 2.2, 0)
    return f

def far_near(o, t, lt, p, talk):
    mountain(o, 4, -12)
    bits(o, lt % 1.6, 3.6, 8.2, -12, ["ffd818", "ff7ab0"], 20)
    fur(o, 1.0, .8)
    man(o, GRUG, -.7, .3, t, lt, 1.2 if p < .5 else .5, "point", "happy", talk)
    return meadow(), (lerp(-1.6, -.4, p), 2.8, lerp(10, 8, ease((p - .5) / .3))), (.4, 1.7, -.5)

def fur(o, x, z):
    n = Node(o)
    n.box((x, .12, z), (1.9, .24, 1.2), "e39a35", r=.1)
    for dx, dz in ((-.5, -.2), (.3, .25), (.6, -.3), (-.1, .3)):
        n.ball((x + dx, .25, z + dz), (.26, .05, .2), "5a3418")

def value(o, t, lt, p, talk):
    table(o, -1.7, -.2); table(o, 2.4, -4)
    for i in range(7):
        for x, z in ((-1.7, -.2), (2.4, -4)):
            Node(o).ball((x + (i % 3 - 1) * .24, 1.05 + (i // 3) * .2, z), (.24, .24, .24), "ff2d63", glow=.95)
    man(o, GRUG, -.2, .4, t, lt, -.9 if p > .5 else .4, "think" if p < .5 else "point", "happy", talk)
    return meadow(), (lerp(.8, -.8, p), 3.0, 9.6), (0, 1.5, -1)

def lie(o, first, x, z, k=1.0):
    R = world.rot(roll=math.pi / 2 * k); P = np.array((x, .9, z))
    for b in o[first:]:
        b[0:3] = P + R @ (np.array(b[0:3]) - P) + np.array((.8 * k, -.3 * k, 0))
        b[6:15] = (R @ np.array(b[6:15]).reshape(3, 3)).flatten()

def bed(o, t, lt, p, talk):
    fur(o, 0, .2)
    n0 = len(o)
    man(o, dict(GRUG, lid=.6, noclub=True), 0, .2, t, lt, 0, "talk", "happy", talk)
    lie(o, n0, 0, .2, ease(p * 4))
    camp_fire(o, 2.3, -.6, t)
    return world.forest(), (lerp(1.2, .2, p), 2.5, lerp(8.8, 7, p)), (0, 1.5, 0)

def blew_it(o, t, lt, p, talk):
    camp_fire(o, 1.3, -.4, t)
    fur(o, -1.6, .2)
    man(o, dict(GRUG, lid=.45, noclub=True), -.3, 0, t, lt, .3, "think", "angry", talk)
    return world.forest(), (lerp(-.8, .2, p), 2.4, lerp(7.4, 6.4, p)), (0, 1.6, 0)

def crowd(o, t, lt, p, talk):
    cols = ("1fb5a8", "f2862a", "7b2fe0", "4ad66d", "e8425a", "ffd23f")
    for i in range(9):
        x, z = (-2.4 + i * 1.2, -2.6) if i < 5 else (-1.8 + (i - 5) * 1.2, 0)
        up = i in (0, 2, 4, 6, 8) and p > .35
        man(o, dict(GUY, shirt=cols[i % 6], hair=("7a4522", "c9963c", "2b2b30")[i % 3]), x, z, t, lt + i * .13, -.12 * x, "wave" if up else "talk", "happy",
            False, seed=i * 3)
    return meadow(), (lerp(-.6, .6, p), 6.0, 12.5), (0, 1.0, -1.8)

def plan(o, t, lt, p, talk):
    x, gait = walk(-2.4, .2, min(p / .85, 1))
    rock(o, 1.5, -.3)
    table(o, -2.4, -1)
    Node(o).ball((-2.4, 1.1, -1), (.5, .34, .5), "f4d9a0")
    man(o, dict(GRUG, gait=gait), x, .4, t, lt, math.pi / 2 if p < .85 else .3, "walk" if p < .85 else "point", "happy", talk)
    return meadow(), (-.2, 3.0, 10.0), (-.1, 1.5, 0)

def small(o, t, lt, p, talk):
    rock(o, 1.0, -.2)
    man(o, GRUG, -.8, .4, t, lt, .7, "point" if p > .5 else "talk", "happy", talk)
    bits(o, lt % 1.4, 1.3, 1.7, .4, ["ffd818", "4ad66d"], 16, power=.6)
    return meadow(), (lerp(.9, -.5, p), 2.5, lerp(8.4, 6.8, p)), (.2, 1.6, 0)

def start_stop(o, t, lt, p, talk):
    for x, h, col in ((.45, 2.36, "4ad66d"), (1.45, 1.88, "ff5a5a")):   # 59% and 47%, to scale
        hh = h * ease(p * 2)
        Node(o).box((x, hh / 2 + .02, .1), (.7, hh + .04, .7), col, r=.1, glow=1.05)
    man(o, GRUG, -.8, .3, t, lt, .4, "point", "happy", talk)
    return meadow(), (lerp(-.4, .4, p), 2.7, lerp(9.6, 8.8, p)), (.2, 1.6, 0)

def proud(o, t, lt, p, talk):
    x, gait = walk(-1.6, 1.2, p)
    rock(o, 3.2, -1)
    for i in range(3): bush(o, -3 + i * 2.4, -3, i < 1 + int(p * 3))
    man(o, dict(GRUG, gait=gait), x, .4, t, lt, math.pi / 2, "walk", "happy", talk)
    return meadow(), (x * .5, 2.8, 9.6), (x * .5, 1.5, 0)

def days(o, t, lt, p, talk):
    pages(o, .9, 2.0, -.3, lt)
    man(o, GUY, -1.1, .3, t, lt, .35, "think" if p < .5 else "talk", "happy", talk)
    return world.bedroom(), (lerp(-.7, .7, p), 2.7, lerp(8.6, 7.4, p)), (0, 1.8, 0)

def try_this(o, t, lt, p, talk):
    table(o, 1.3, .4)
    Node(o).box((1.3, .95, .4), (.7, .05, .55), "f4f2ff", r=.01)
    for i in range(3):
        if p > .2 + i * .22:
            Node(o).box((1.3, 2.0 + i * .55, .4), (.42, .42, .12), "4ad66d", r=.08, glow=1.15)
    man(o, GUY, -.7, .2, t, lt, .4, "point" if p < .7 else "wave", "happy", talk)
    return world.bedroom(), (lerp(.7, -.5, p), 2.8, lerp(8.8, 7.6, p)), (.2, 2.0, 0)

def feast(grin):
    def f(o, t, lt, p, talk):
        table(o, .9, .6)
        for i in range(5):
            Node(o).ball((.55 + i * .18, 1.05 + (i % 2) * .14, .6), (.36, .3, .36), "f4d9a0")
        man(o, GRUG, -.8, .2, t, lt % 1.1 if grin else lt, .6, "wave" if grin else "point", "happy", talk)
        if grin: bits(o, lt, .9, 1.4, .7, ["ffd818", "ff7ab0", "58d8ff"])
        return meadow(), (lerp(.6, -.4, p), 2.6, lerp(8.6, 7, p)), (0, 1.6, 0)
    return f

film.SHOTS = [
 (alarm, "It's January second. Dave's alarm screams. Six a.m. Gym day."),
 (yesterday, "Yesterday, Dave was a brand new man."),
 (snooze, "Today... he's hitting snooze."),
 (meet, "What happened to Dave? Ask Grug."),
 (spring, "Grug wakes up. Snow's gone. No calendar on the cave wall, so Grug calls it: new year!"),
 (vow, "\"New Grug,\" he says. \"New Grug run to big mountain every sunrise!\""),
 (research, "And that fresh start push is real. Researchers found diet searches and gym visits jump after dates like New Year's."),
 (catch, "But here's the catch. That study measured people starting. Not people sticking with it."),
 (day(1, "run"), "Day one, Grug sprints."),
 (day(2, "run"), "Day two, he jogs."),
 (day(3, "walk"), "Day three... it's raining."),
 (far_near, "The mountain's reward is far away. The warm fur is right here."),
 (value, "And we tend to value a reward less the longer we have to wait for it."),
 (bed, "So Grug rolls over. \"Old Grug was not so bad.\""),
 (blew_it, "And Grug thinks, \"Well. Grug blew it.\" Big sigh."),
 (crowd, "But one bad day isn't the end of the story. In a Swedish study, over half of those who answered said they were still succeeding a year later."),
 (plan, "So Grug changes the plan. Not \"stop being lazy.\" Just \"after breakfast, walk to the big rock.\""),
 (small, "Try it small. Keep it simple. And if you can, make it something to do, not something to quit."),
 (start_stop, "And in that study, people starting something said they did a bit better than people trying to stop something."),
 (proud, "Day ten. Day twenty. Grug's still walking. Kind of proud, actually."),
 (days, "How long till it's automatic? One study found it typically took about sixty-six days, but it ranged from eighteen to two hundred and fifty-four."),
 (try_this, "So try this. Pick one thing. Say when and where you'll do it. Miss a day? No drama. Just do it the next one."),
 (feast(False), "Grug made one more resolution. Never, ever skip second breakfast."),
 (feast(True), "He hasn't missed once."),
]

SPEAKS = (vow, bed)      # shots where a character says the quoted words; everything else is the narrator

def own_line(i, t, marks):
    fn, text = film.SHOTS[i]
    if fn not in SPEAKS: return False
    flags = [n % 2 == 1 for n, part in enumerate(text.split('"')) for _ in part.split()]
    return any(q and a <= t <= b + .04 for q, (a, b, _) in zip(flags, marks))

_frame = film.frame_bytes
def frame_bytes(i, k, frames, marks, t0, level=None):
    CUR["t"] = t0 + k / FPS
    if not own_line(i, k / FPS, marks): level = 0.0
    elif level is None: level = .6 if (k // 3) % 2 else .2
    return _frame(i, k, frames, marks, t0, level)
film.frame_bytes = frame_bytes
film.CUTS = ((1.2, 0.0, 0.0), (1.08, .15, .1), (1.28, -.14, 0.0), (1.12, -.16, .05))   # wider, nothing cut off
film.WIDE = tuple(f for f, _ in film.SHOTS)              # gentle zooms only, so nobody leaves the frame

def mix(data):
    voice = np.concatenate([d[2] for d in data])
    voice *= .8 / max(np.percentile(np.abs(voice), 99.7), 1e-6)
    n, g = len(voice), np.random.default_rng(2)
    music, fx = np.zeros(n, np.float32), np.zeros(n, np.float32)
    def add(buf, t, sig, vol):
        i = int(t * SR); sig = sig[:max(0, n - i)]; buf[i:i + len(sig)] += sig * vol
    def x(d): return np.arange(int(d * SR)) / SR
    def kick(f, d=.4):
        a = x(d); return np.sin(2 * np.pi * (f * a + f * .6 * (1 - np.exp(-a * 30)) / 30)) * np.exp(-a * 9)
    def hiss(d, k): a = x(d); return g.standard_normal(len(a)) * np.exp(-a * k)
    def note(f, d=.3): a = x(d); return (np.sin(2 * np.pi * f * a) + .3 * np.sin(4 * np.pi * f * a)) * np.exp(-a * 9)
    starts = np.cumsum([0] + [d[0] / FPS for d in data])
    fns = [s[0] for s in film.SHOTS]
    low, high = starts[10], starts[15]                    # rain to "blew it": slow and quiet
    mel = [523, 0, 659, 587, 0, 440, 523, 0, 392, 440, 523, 0, 659, 0, 587, 0]
    t, k = 0.0, 0
    while t < n / SR - .3:
        sad = low <= t < high
        if sad:
            if k % 4 == 0: add(music, t, note((220, 196, 175, 196)[k // 4 % 4], .9), .3)
        else:
            if k % 8 in (0, 3, 4): add(music, t, kick(64 if k % 8 == 0 else 88), .5)
            if k % 8 in (2, 6): add(music, t, hiss(.12, 35), .13)
            add(music, t, hiss(.05, 90), .06 if k % 2 else .03)
            if mel[k % 16]: add(music, t, note(mel[k % 16]), .15)
            if k % 4 == 0: add(music, t, note(131 if k % 8 == 0 else 98, .5), .28)
        t += .27; k += 1
    for i in range(int((starts[1] - .1) / .18)):         # alarm beeps for the whole first shot
        add(fx, .05 + i * .18, note(1320, .12), .25 if i < 8 else .09)
    for i in range(int((starts[3] - starts[2]) * .5 / .18)):
        add(fx, starts[2] + i * .18, note(1320, .12), .09)
    for i in range(int((starts[11] - starts[10]) / .03)): add(fx, starts[10] + i * .03, hiss(.06, 60), .07)    # rain
    ny = starts[4] + data[4][1][-2][0]                    # chime on "new year!"
    for i, f in enumerate((523, 659, 784, 1047)): add(fx, ny + i * .09, note(f, .5), .2)
    for shot in (3, 16, 23):
        for i, f in enumerate((523, 659, 784, 1047)): add(fx, starts[shot] + i * .09, note(f, .5), .2)
    for shot in range(1, len(fns)):                       # soft whoosh on each new scene
        a = x(.16); add(fx, starts[shot] - .08, g.standard_normal(len(a)) * np.sin(np.pi * a / .16), .045)
    c = np.cumsum(np.insert(np.abs(voice), 0, 0))
    env = (c[np.minimum(np.arange(n) + 1200, n)] - c[np.maximum(np.arange(n) - 1200, 0)]) / 2400
    music *= 1 - .6 * np.clip(env / .05, 0, 1)
    m = np.tanh((voice + music * .5 + fx * .7) * 1.05); m[-SR:] *= np.linspace(1, 0, SR)
    with wave.open("build/ny/mix.wav", "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((m * 30000).astype(np.int16).tobytes())

if __name__ == "__main__":
    subprocess.run("gcc -O3 -march=native -ffast-math -fopenmp render.c -o render -lm", shell=True, check=True)
    os.makedirs("build/ny", exist_ok=True)
    data = film.voices()
    frames, marks, audio = data[-1]                       # room after the last word, so the fade spares it
    data[-1] = (frames + 36, marks, np.concatenate([audio, np.zeros(36 * SR // FPS, np.float32)]))
    starts = np.cumsum([0] + [d[0] for d in data])
    print("seconds", starts[-1] / FPS, flush=True)
    ray = film.tracer()
    if sys.argv[1] == "stills":
        import cv2
        at = float(sys.argv[sys.argv.index("--at") + 1]) if "--at" in sys.argv else .6
        sheet = [cv2.resize(film.shot_frame(ray, i, int(d[0] * at), d[0], d[1], starts[i] / FPS), (270, 480),
                            interpolation=cv2.INTER_AREA) for i, d in enumerate(data)]
        rows = [np.hstack(sheet[i:i + 6]) for i in range(0, 24, 6)]
        cv2.imwrite("sheet.jpg", cv2.cvtColor(np.vstack(rows), cv2.COLOR_RGB2BGR))
    else:
        mix(data)
        for i, (frames, marks, audio) in enumerate(data):
            out = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
                f"build/ny/s{i}.mp4"], stdin=subprocess.PIPE)
            for k in range(frames):
                out.stdin.write(film.shot_frame(ray, i, k, frames, marks, starts[i] / FPS, audio).tobytes())
            out.stdin.close()
            if out.wait(): sys.exit("ffmpeg failed")
            print("shot", i, "done", flush=True)
        open("build/ny/list.txt", "w").write("".join(f"file 's{i}.mp4'\n" for i in range(len(data))))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", "build/ny/list.txt", "-i", "build/ny/mix.wav",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", "newyear.mp4"], check=True)
        print("DONE", flush=True)
