"""The Grug film: script in SHOTS, scenes below, Andrew voice via edge-tts.

    python3 film.py full            make "grug.mp4" (needs internet for the voice)
    python3 film.py full --test     silent voice, no internet
    python3 film.py stills --test   test pictures (sheet.jpg)
"""
import asyncio, math, random, struct, subprocess, sys, wave, os
import numpy as np
import world
from world import Node, rgb, rot

src = open("make_video.py").read().split("async def main")[0]
mv = {"__file__": os.path.abspath("make_video.py"), "__name__": "mv"}
exec(src, mv)                       # the project's own glow() and word captions
W, H, FPS, glow, caption = 1080, 1920, 24, mv["glow"], mv["caption"]
mv["CAPTION_Y"] = .75
mv["ENERGY"] = (5, 2, 4)            # relaxed storyteller: rate %, pitch Hz, swing
S = math.sin

GRUG = dict(world.CAVEMAN, bend=True)
GUY = dict(shirt="2f7fe0", pants="39406a", skin="d79a6c", hair="241812", shoes="eeeeee", bend=True)

def ease(x):
    x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k

def squash(boxes, first, x, z, sy):
    w = 1 / math.sqrt(sy)
    for b in boxes[first:]:
        b[0], b[1], b[2] = x + (b[0] - x) * w, b[1] * sy, z + (b[2] - z) * w
        b[3] *= w; b[4] *= sy; b[5] *= w

def man(o, look, x, z, t, lt, yaw=0.0, action="talk", mood="happy", talk=False, y=0.0, seed=0):
    n0 = len(o)
    world.person(o, x, z, yaw, t, mood, look, action, talk, lt, seed)
    sy = 1 + .025 * S(t * 3 + seed)                      # breathing
    if action == "jump":
        if lt < .12: sy = 1 - .2 * S(lt / .12 * math.pi / 2)
        elif lt < .55: sy = 1.12
        else: sy = 1 - .2 * math.exp(-7 * (lt - .55)) * math.cos(22 * (lt - .55))
    squash(o, n0, x, z, sy)
    if y:
        for b in o[n0:]: b[1] += y
    if action in ("walk", "run"):                        # dust at the feet
        for i in range(5):
            q = (t * 3 + i / 5) % 1
            d = .2 * (1 - q)
            Node(o).ball((x - S(yaw) * q * 1.2 + .2 * S(i * 7), .08 + q * .3, z - math.cos(yaw) * q), (d, d, d), "d9c9a0", glow=.8)

def camp(o, t, lt, p, talk):
    """Grown-ups asleep round the fire, one always awake."""
    fire(o, 0, .9, t)
    awake = int(lt / 1.6) % 3
    for i, (x, z, yaw) in enumerate(((-1.6, .2, .6), (0, -.9, 0), (1.6, .2, -.6))):
        up = i == awake
        man(o, dict(GRUG, noclub=True), x, z, t, lt, yaw, "talk", "happy", False, y=0 if up else -.6, seed=i * 3)
        if up:
            Node(o).ball((x, 3.55 + .1 * S(t * 6), z), (.2, .2, .2), "ffd818", glow=1.15)
    return night(), (S(-.5 + p) * 9.5, 3.4, math.cos(-.5 + p) * 9.5), (0, 1.3, 0)

def fire(o, x, z, t):
    n = Node(o, (x, 0, z))
    for a in range(3): n.box((0, .12, 0), (1.2, .2, .22), "6a4128", r=.09, yaw=a * 1.05)
    for i in range(9):
        p = (t * 1.5 + i / 9) % 1
        d = .42 * (1 - p) + .07
        n.ball((.25 * S(i * 4 + t * 6) * (1 - p), .25 + p * 1.5, .22 * math.cos(i * 3)), (d, d * 1.3, d),
               "ffb01a" if p < .3 else "ff5a10", glow=1.15)

def bush(o, x, z, berries, shake=0.0):
    n = Node(o, (x + .09 * S(shake * 34) if shake else x, 0, z))
    for px, py, d in ((0, .55, 1.25), (-.6, .4, .85), (.6, .4, .85), (0, 1.05, .8)):
        n.ball((px, py, 0), (d, d * .9, d), "2f9a48")
    if berries:
        r = random.Random(4)
        for _ in range(18):
            n.ball((r.uniform(-.75, .75), r.uniform(.25, 1.25), .58), (.17, .17, .17), "ff2d63", glow=.95)

def tiger(o, x, z, t, heading, speed=1.0):
    """Head is on the local +z side and the body is turned to the way it travels."""
    ph = t * 13 * speed
    root = Node(o, (x, abs(S(ph)) * .16 * speed, z), rot(heading))
    body = root.joint((0, .95, 0), pitch=.07 * S(ph) * speed)
    org, dk, cream = "f08a1e", "2a1a12", "fff0d4"
    body.box((0, 0, 0), (.85, .8, 2.1), org, r=.35)
    body.box((0, -.3, 0), (.6, .3, 1.7), cream, r=.14)
    for zz in (-.65, -.2, .25):
        body.box((0, .2, zz), (.9, .5, .13), dk, r=.04)
    for i, (lx, lz) in enumerate(((-.28, .75), (.28, .75), (-.28, -.75), (.28, -.75))):
        sw = S(ph + (0 if lz > 0 else math.pi) + (.5 if lx > 0 else 0)) * .75 * speed
        leg = root.joint((lx, .8, lz), pitch=-sw)
        leg.box((0, -.34, 0), (.27, .7, .3), org, r=.12)
        leg.box((0, -.72, .08), (.3, .18, .42), cream, r=.08)
    hd = body.joint((0, .38, 1.2), pitch=-.05 * S(ph), yaw=0 if speed else .25 * S(t * 2))
    hd.box((0, .1, 0), (.95, .82, .72), org, r=.3)
    for k in (-1, 1):
        hd.ball((k * .36, .58, -.02), (.3, .34, .18), org)
        hd.ball((k * .2, .22, .35), (.2, .16, .06), "ffe733", glow=1.1)
        hd.ball((k * .2, .22, .385), (.05, .13, .02), "101010", glow=.5)
    hd.box((0, -.12, .34), (.56, .32, .24), cream, r=.14)
    hd.ball((0, -.03, .47), (.18, .12, .08), dk)
    tail = body.joint((0, .2, -1.05), pitch=-.6 + .25 * S(t * 7), yaw=.4 * S(t * 4))
    tail.box((0, 0, -.45), (.18, .18, .95), org, r=.08)
    tail.box((0, 0, -.98), (.2, .2, .2), dk, r=.09)

def phone(o, x, y, z, t, s=1.0, lit=True, flat=False, col="58d8ff"):
    n = Node(o, (x, y, z))
    if flat:
        n.box((0, 0, 0), (.42 * s, .09, .75 * s), "1b1c24", r=.03)
        if lit: n.box((0, .055, 0), (.34 * s, .02, .64 * s), col, r=.005, glow=1.2)
    else:
        n.box((0, 0, 0), (.45 * s, .82 * s, .08 * s), "1b1c24", r=.06 * s)
        if lit: n.box((0, 0, .05 * s), (.37 * s, .7 * s, .02 * s), col, r=.008, glow=1.15)

def meadow(dusk=False):
    o, r = [], random.Random(9)
    n = Node(o)
    n.box((0, -.5, 0), (80, 1, 80), "62b446" if not dusk else "5d9a48", r=0)
    for x, z, d in ((-9, -26, 13), (6, -30, 17), (16, -24, 11)):
        n.ball((x, 0, z), (d, d * .8, d * .6), "6f8fd0" if not dusk else "8a5a8a")
    for _ in range(16):
        x = r.choice((-1, 1)) * r.uniform(3.2, 10)
        world._tree(n, x, r.uniform(-14, -3), r, ["3fae4a", "56c24f", "2f9444"])
    for _ in range(36):
        n.ball((r.uniform(-5, 5), .09, r.uniform(-3, 5)), (.15, .15, .15), r.choice(["ffffff", "ffdf4a", "ff7ab0"]))
    if dusk: return o, rgb("5a2f8a"), rgb("ffb070"), .5, .006, .6
    return o, rgb("3f93ee"), rgb("8fc4f4"), .56, .004, .54

def night():
    return world.forest()

def bits(o, lt, x, y, z, cols, n=34, seed=2, power=1.0):
    r = random.Random(seed)
    for i in range(n):
        vx, vy, vz = r.uniform(-2.6, 2.6), r.uniform(2, 6), r.uniform(-.5, 2.2)
        tt = min(lt, (vy + math.sqrt(vy * vy + 24 * y)) / 12)
        Node(o).box((x + vx * tt * power, max(.08, y + vy * tt - 6 * tt * tt), z + vz * tt), (.14, .09, .14),
                    r.choice(cols), r=.02, glow=1.05, yaw=i + tt * 7, pitch=tt * 9)

# ---------- shots: f(o, t, lt, p, talk) -> (set, camera eye, target) ----------
def sleep_shot(o, t, lt, p, talk):
    man(o, GRUG, -.3, 0, t, lt, .25, "talk", "happy", False, y=-.55)
    fire(o, 1.35, .6, t)
    for i in range(3):
        q = (lt * .5 + i / 3) % 1
        d = .12 + q * .18
        for dx, dy, w, h in ((0, .5, 1, .22), (0, 0, .25, 1), (0, -.5, 1, .22)):
            Node(o).box((-.9 - q * .5 + dx * d, 2.4 + q * 1.4 + dy * d, .2), (d * w, d * h, .05), "cfe0ff", r=.01, glow=1.1,
                        roll=-.6 if h == 1 else 0)
    return night(), (lerp(1.5, .4, p), 2.6, lerp(10.5, 8, p)), (0, 1.6, 0)

def wake_shot(o, t, lt, p, talk):
    man(o, GRUG, -.3, 0, t, lt, .15, "jump", "scared", talk)
    fire(o, 1.35, .6, t)
    return night(), (0, 2.4, lerp(8, 5.6, ease(lt / .3))), (-.2, 2.1, 0)

def phone_close(o, t, lt, p, talk):
    man(o, GUY, 0, 0, t, lt, .12, "think", "happy", talk)
    phone(o, .1, 1.75, .75, t)
    return world.bedroom(), (lerp(-1.6, 1.0, p), 2.5, 5.6), (0, 2.0, 0)

def meet(o, t, lt, p, talk):
    man(o, GRUG, 0, 0, t, lt, .1 * S(t), "wave" if lt < 1.6 else "talk", "happy", talk)
    bits(o, lt, 0, 3.2, 0, ["ffd818", "ff5a5a", "58d8ff", "4ad66d"], power=.7)
    return meadow(), (lerp(-1.8, .6, ease(p)), 2.4, lerp(9, 6.4, ease(p))), (0, 1.9, 0)

def no_walls(o, t, lt, p, talk):
    a = lt * 1.1
    man(o, GRUG, 0, 0, t, lt, .9 * S(a * 1.6), "point" if int(lt * 1.2) % 2 else "talk", "happy", talk)
    fire(o, -1.5, .5, t)
    return night(), (S(-.6 + p * 1.2) * 9, 3.2, math.cos(-.6 + p * 1.2) * 9), (0, 1.6, 0)

def rustle(o, t, lt, p, talk):
    man(o, GRUG, -1.0, .3, t, lt, 1.0, "talk", "scared", talk)
    bush(o, 1.15, -.5, False, shake=lt)
    if p > .45:
        for k in (-1, 1): Node(o).ball((1.15 + k * .2, .85, .2), (.2, .13, .05), "ffe733", glow=1.15)
    for i in range(6):
        q = (lt * 1.4 + i / 6) % 1
        Node(o).box((1.15 + (i - 2.5) * .4 * q, 1.3 + q - q * q * 2, .2), (.16, .05, .1), "56c24f", r=.01, roll=q * 8 + i)
    return night(), (lerp(.8, .1, p), 2.3, lerp(9, 7, p)), (0, 1.3, 0)

def patrol(o, t, lt, p, talk):
    x = lerp(-1.7, .6, min(p * 1.5, 1))
    moving = p < .66
    man(o, GRUG, x, 0, t, lt, math.pi / 2 if moving else .2, "walk" if moving else "point", "scared", talk)
    fire(o, 1.7, -.5, t)
    return night(), (.3, 2.6, 8.6), (0, 1.6, 0)

def sleeper_vs_tiger(o, t, lt, p, talk):
    # the sleepy one sees the tiger late and legs it, the tiger follows him head first
    run = ease((p - .3) / .1)
    gx = 0.2 - 5 * max(0, p - .35) * 1.4
    man(o, GRUG, gx, .6, t, lt, -math.pi / 2 if run else .3, "run" if run else "talk", "scared" if run else "happy",
        talk, y=0 if run else -.4, seed=3)
    tx = lerp(7.8, 2.7, ease(p / .4)) - 6 * max(0, p - .4)
    tiger(o, tx, .6, t, -math.pi / 2)
    return meadow(), (lerp(.5, -1.2, p), 2.9, 10.5), (lerp(.5, -1.2, p), 1.4, 0)

def tiger_close(o, t, lt, p, talk):
    z = lerp(-4.5, .8, p)
    tiger(o, 0, z, t, 0.0, .8)
    return night(), (.9, 1.8, 7.2), (0, 1.3, z * .4)

def up_tree(o, t, lt, p, talk):
    n = Node(o)
    n.box((0, 1.1, -.4), (.7, 2.2, .7), "6a4128", r=.2)
    n.box((0, 2.25, .1), (2.4, .35, .9), "6a4128", r=.14)
    for dx, dy, d in ((-1.2, 4.4, 1.7), (1.2, 4.5, 1.8), (0, 5.2, 2.0)):
        n.ball((dx, dy, -1.0), (d, d * .9, d), "3fae4a")
    man(o, dict(GRUG, noclub=True), 0, .2, t, lt, 0, "wave" if p > .5 else "talk", "scared", talk, y=2.4)
    n.box((1.5, .13, 1.9), (.9, .13, .13), "7a4a25", r=.05); n.box((2.1, .19, 1.9), (.52, .36, .36), "8a572e", r=.13)
    tiger(o, .7 * S(t * 1.5), 1.6, t, math.pi / 2 if math.cos(t * 1.5) > 0 else -math.pi / 2, .5)
    return meadow(), (lerp(1.6, -1.0, p), 3.0, 11.5), (0, 2.4, 0)

def family(o, t, lt, p, talk):
    man(o, GRUG, -1.15, 0, t, lt, .35, "talk", "happy", talk)
    n0 = len(o)
    world.person(o, 0, 0, -.3, t, "happy", GRUG, "jump" if lt % 1.2 < .6 else "wave", False, lt % 1.2, 5)
    for b in o[n0:]:                      # shrink into a cave kid
        for j in range(6): b[j] *= .62
        b[0] += 1.1; b[2] += .5
        if b[19] > 0: b[19] *= .62
    fire(o, .1, 1.3, t)
    return meadow(True), (lerp(-1, 1, p), 2.6, 9.2), (0, 1.5, 0)

def search(stage):
    def f(o, t, lt, p, talk):
        x = lerp(-2.6, -.9, ease(p / .45))
        walking = p < .45
        man(o, GRUG, x, .3, t, lt, 1.2 if walking else .45, "walk" if walking else ("think" if p > .55 else "talk"),
            "happy", talk)
        bush(o, .9, -.3, False, shake=0 if walking else (lt if p < .7 else 0))
        if not walking:
            for i in range(5):
                q = (lt + i / 5) % 1
                Node(o).box((.9 + (i - 2) * .35, 1.5 - q * 1.4, .5), (.15, .04, .1), "8fce5a", r=.01, roll=q * 7)
        side = -1 if stage else 1
        return meadow(True), (side * lerp(1.4, .3, p), 2.6, lerp(9.2, 7.8, p)), (0, 1.3, 0)
    return f

def jackpot(o, t, lt, p, talk):
    man(o, GRUG, -.85, .3, t, lt, .35, "jump" if lt % .8 < .55 else "talk", "happy", talk)
    bush(o, .9, -.2, True)
    bits(o, lt, .9, 1.3, .4, ["ff2d63", "ffd818", "ff7ab0"])
    return meadow(True), (lerp(-.5, .5, p), 2.5, lerp(9.5, 7.6, ease(lt / .3))), (0, 1.7, 0)

def keep_looking(o, t, lt, p, talk):
    for i, x in enumerate((-2.6, 2.4)): bush(o, x, -2, i == 1)
    x = lerp(-1.8, 1.4, p)
    man(o, GRUG, x, .5, t, lt, math.pi / 2, "walk", "happy", talk)
    return meadow(True), (x * .5, 2.8, 9.5), (x * .5, 1.4, 0)

def feed(col, mood, action):
    def f(o, t, lt, p, talk):
        man(o, GUY, -.5, 0, t, lt, .3, action, mood, talk)
        phone(o, .75, 2.2, .5, t, 2.4, col=col)
        if lt < .25:
            phone(o, .75, 2.2 + lerp(0, 2.5, lt / .25), .62, t, 1.5, col="ffffff")
        if action == "jump":
            bits(o, lt, .75, 2.4, .7, ["ff2d63", "ffd818", "58d8ff"], 24)
        return world.bedroom(), (lerp(-.4, .6, p), 2.6, lerp(7.6, 6.8, p)), (.1, 2.0, 0)
    return f

def table(o, x, z):
    n = Node(o)
    n.box((x, .85, z), (1.2, .14, .9), "8a5a32", r=.05)
    for k in (-.45, .45): n.box((x + k, .4, z), (.13, .8, .13), "6a4128", r=.04)

def put_away(o, t, lt, p, talk):
    table(o, 1.25, .4)
    k = ease(p / .7)
    x = lerp(-1.6, .2, k)
    man(o, GUY, x, .4, t, lt, math.pi / 2 if p < .7 else .2, "walk" if p < .7 else "point", "happy", talk)
    if p < .7: phone(o, x + .55, 1.6, .9, t, .9)
    else: phone(o, 1.25, .99, .4, t, flat=True, col="4ad66d")
    return world.bedroom(), (.2, 3.0, 9.0), (0, 1.5, 0)

def alerts_off(o, t, lt, p, talk):
    table(o, 0, .6)
    phone(o, 0, .99, .6, t, flat=True, lit=p < .6)
    man(o, GUY, 0, -.6, t, lt, 0, "point" if p < .6 else "talk", "happy", talk)
    for i, col in enumerate(("ff4a4a", "ffd23f", "4ad66d", "c46bff")):
        d = .38 * max(0, 1 - ease((p - .2 - i * .1) / .12))
        if d > .02:
            a = t * 2 + i * 1.57
            Node(o).ball((S(a) * 1.25, 2.5 + .25 * S(t * 4 + i), math.cos(a) * .6 + .5), (d, d, d), col, glow=1.2)
    return world.bedroom(), (lerp(-.8, .8, p), 3.0, 8.2), (0, 1.7, 0)

def grug_visits(o, t, lt, p, talk):
    man(o, GUY, .9, .2, t, lt, -.5, "talk", "happy", False)
    k = ease(p / .55)
    man(o, GRUG, lerp(-3.4, -.8, k), .4, t, lt, math.pi / 2 if k < 1 else .4, "walk" if k < 1 else "think", "happy", talk, seed=2)
    table(o, .1, 1.7); phone(o, .1, .99, 1.7, t, flat=True, lit=S(t * 9) > 0)
    return world.bedroom(), (0, 3.0, 9.4), (0, 1.6, 0)

def windup(o, t, lt, p, talk):
    table(o, .7, .8); phone(o, .7, .99, .8, t, flat=True)
    k = ease(p / .7)                      # slow lift, with a tremble at the top
    pose = (lerp(.6, 2.7, k) + .05 * S(t * 30) * k, lerp(.45, -.7, k))
    man(o, dict(GRUG, swing=pose), -.6, .65, t, lt, .95, "talk", "angry", talk)
    return world.bedroom(), (lerp(1.2, .2, p), 2.6, lerp(9, 6.8, p)), (0, 2.0, 0)

def smash(o, t, lt, p, talk):
    table(o, .7, .8)
    k = ease(lt / .1)                     # fast drop, then a little bounce
    bounce = .25 * math.exp(-6 * lt) * abs(S(lt * 18))
    man(o, dict(GRUG, swing=(lerp(2.7, .95, k) + bounce, lerp(-.7, 1.75, k))), -.6, .65, t, lt, .95, "talk",
        "happy" if lt > 1 else "angry", talk)
    bits(o, lt, .7, 1.1, .9, ["58d8ff", "c8ccd8", "3a3c48"], 46)
    sh = max(0, .5 - lt) * .5
    return world.bedroom(), (sh * S(t * 60), 2.8 + sh * S(t * 47), 8.6), (0, 1.6, 0)

def outro(o, t, lt, p, talk):
    man(o, GRUG, -.65, 0, t, lt, .2, "wave", "happy", talk)
    man(o, GUY, .75, 0, t, lt, -.2, "wave" if p > .3 else "talk", "happy", False, seed=4)
    bits(o, lt % 2, 0, 3.5, -.3, ["ffd818", "ff5a5a", "58d8ff", "4ad66d"], 30)
    return meadow(), (lerp(.8, -.4, p), 2.6, lerp(7.6, 9.4, p)), (0, 1.8, 0)

SHOTS = [
 (wake_shot, "It's two in the morning. Your eyes pop open."),
 (phone_close, "No noise. No bad dream. And before you've even thought about it, your phone's in your hand."),
 (meet, "Why? Here's one way to picture it. Meet Grug."),
 (no_walls, "Grug lived a long, long time ago. No doors. No locks. Just a fire, his family, and a whole lot of dark."),
 (rustle, "One night, he's almost asleep, when... crack! A twig."),
 (patrol, "Is it the wind? Or something hungry?"),
 (tiger_close, "Two yellow eyes stare back at him."),
 (up_tree, "Grug's up that tree so fast, he forgets his club."),
 (camp, "Now here's the cool part. Researchers put motion trackers on grown-ups in a hunter-gatherer camp in Tanzania. Almost all night, at least one of them seemed to be awake, or only lightly asleep."),
 (camp, "Some scientists think that works like a night watch. It's still an idea being tested."),
 (search(0), "But Grug's got another problem. Next morning, he's starving."),
 (search(1), "He checks a bush. Nothing. Another one. Nothing. He almost gives up."),
 (jackpot, "And then... berries! Everywhere!"),
 (keep_looking, "After a few lucky bushes, he finds it hard to walk past one without peeking. Because maybe this is the one."),
 (feed("ff3d8a", "happy", "point"), "Your phone? That's a bush that never runs out."),
 (feed("c89a70", "angry", "think"), "Boring email. Boring ad. Another boring email."),
 (feed("ff3d8a", "happy", "jump"), "Then your best friend sends the funniest video you've ever seen. Jackpot!"),
 (feed("58d8ff", "happy", "talk"), "A nice surprise like that can give your brain a burst of dopamine. And once it learns a buzz might mean something good, just the buzz can get it going. That's mostly from animal studies, but sound familiar?"),
 (put_away, "So tonight, here's an experiment. Park your phone across the room, and give it a rest for half an hour before you sleep."),
 (alerts_off, "And bundle your notifications, so they show up a few times a day, instead of all day long."),
 (grug_visits, "Grug? Grug had his own idea."),
 (windup, "Hold still, little buzzing rock."),
 (smash, "Smash!"),
 (outro, "Please don't try Grug's method. Phones are expensive, and Grug doesn't have a job."),
]
SR = 24000

def voices():
    """Andrew reads each line; word times come back with the audio."""
    out = []
    os.makedirs("build", exist_ok=True)
    for i, (fn, text) in enumerate(SHOTS):
        path = f"build/{i}.wav"
        mood = "scared" if fn in (rustle, patrol, tiger_close) else "happy"
        marks = asyncio.run(mv["speak"](text, path, {"no": i, "mood": mood}))
        with wave.open(path) as f:
            a = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768
        end = marks[-1][1] + .2
        a = a[:int(end * SR)]
        lead, tail = .12, {jackpot: .6, smash: 1.4, outro: 1.6, tiger_close: .5}.get(fn, .2)
        frames = math.ceil((lead + len(a) / SR + tail) * FPS)
        seg = np.zeros(frames * SR // FPS, np.float32)
        s = int(lead * SR); seg[s:s + len(a)] = a[:len(seg) - s]
        out.append((frames, [(lead + st, lead + en, w) for st, en, w in marks], seg))
    return out

def mix(data):
    voice = np.concatenate([d[2] for d in data])
    voice *= .8 / np.percentile(np.abs(voice), 99.7)
    n, g = len(voice), np.random.default_rng(1)
    music, fx = np.zeros(n, np.float32), np.zeros(n, np.float32)
    def add(buf, t, sig, vol):
        i = int(t * SR); sig = sig[:max(0, n - i)]; buf[i:i + len(sig)] += sig * vol
    def x(d): return np.arange(int(d * SR)) / SR
    def kick(f, d=.4):
        a = x(d); return np.sin(2 * np.pi * (f * a + f * .6 * (1 - np.exp(-a * 30)) / 30)) * np.exp(-a * 9)
    def hiss(d, k): a = x(d); return g.standard_normal(len(a)) * np.exp(-a * k)
    def note(f, d=.3): a = x(d); return (np.sin(2 * np.pi * f * a) + .3 * np.sin(4 * np.pi * f * a)) * np.exp(-a * 9)
    starts = np.cumsum([0] + [d[0] / FPS for d in data])
    fns = [s[0] for s in SHOTS]
    at = lambda f: starts[fns.index(f)]
    mel = [392, 0, 494, 0, 587, 494, 440, 0, 392, 0, 330, 392, 440, 0, 494, 523]
    t, k, comic = 0.0, 0, at(search(0)) if False else starts[10]
    while t < n / SR - .3:
        if not at(windup) <= t < at(smash) + 1.2:
            p = k % 8
            if p in (0, 3, 4): add(music, t, kick(62 if p == 0 else 84), .55)
            if p in (2, 6): add(music, t, kick(135, .25), .3); add(music, t, hiss(.12, 35), .12)
            add(music, t, hiss(.05, 90), .07 if k % 2 else .035)
            if t >= comic:
                if mel[k % 16]: add(music, t, note(mel[k % 16]), .17)
                if k % 4 == 0: add(music, t, note(98 if k % 8 == 0 else 131, .5), .3)
        t += .27; k += 1
    # effects
    a = x(.5); add(fx, at(wake_shot), np.sin(2 * np.pi * (300 * a + 900 * a * a)) * np.exp(-a * 5), .5)
    for i in range(20): add(fx, at(rustle) + .2 + i * .13, hiss(.09, 40), .12)
    a = x(1.5); growl = np.sin(2 * np.pi * 75 * a + 3 * np.sin(2 * np.pi * 28 * a)) * np.sin(np.pi * a / 1.5)
    add(fx, at(tiger_close) + 1.0, growl, .4)
    for i, f in enumerate((523, 659, 784, 1047)):
        add(fx, at(jackpot) + i * .11, note(f, .6), .3); add(fx, at(meet) + i * .09, note(f, .5), .2)
    for f in (feed,):
        for i in range(14, 18):
            a = x(.18); add(fx, starts[i], np.sin(2 * np.pi * (500 * a + 2500 * a * a)) * np.sin(np.pi * a / .18), .25)
    for i in range(8): add(fx, at(windup) + i * .2, kick(90 + i * 12, .2), .2 + i * .05)
    add(fx, at(smash), hiss(1.0, 5), .55); add(fx, at(smash), kick(48, 1.0), .9)
    env = np.convolve(np.abs(voice), np.ones(2400) / 2400, "same") if n < 1e6 else None
    if env is None:
        c = np.cumsum(np.insert(np.abs(voice), 0, 0))
        env = (c[np.minimum(np.arange(n) + 1200, n)] - c[np.maximum(np.arange(n) - 1200, 0)]) / 2400
    music *= 1 - .6 * np.clip(env / .05, 0, 1)      # beat dips while the voice talks
    m = voice + music * .55 + fx * .7
    m = np.tanh(m * 1.05); m[-SR:] *= np.linspace(1, 0, SR)
    with wave.open("build/mix.wav", "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((m * 30000).astype(np.int16).tobytes())

CUTS = ((1.0, 0.0, 0.0), (.74, .26, .15), (1.1, -.22, 0.0), (.82, -.3, .1))   # zoom, angle, lift
WIDE = (tiger_close, up_tree, camp, put_away, grug_visits, keep_looking)

def camera(fn, eye, tgt, t, lt, dur):
    every = dur / max(1, round(dur / 1.6))
    n = int(lt / every)
    zoom, ang, lift = CUTS[n % len(CUTS)]
    if fn in WIDE: zoom = max(zoom, .9)
    age = lt - n * every
    zoom *= 1 + .09 * math.exp(-9 * age) - .025 * age          # pop on the cut, then creep in
    e, g = np.array(eye, float), np.array(tgt, float)
    g[1] += lift
    v = rot(ang) @ (e - g) * zoom
    drift = np.array([S(t * 1.7) + .5 * S(t * 3.1), S(t * 2.3), 0]) * .025
    return tuple(g + v + drift), tuple(g + drift)

def life(o, t, outdoors):
    """Fireflies or butterflies, so nothing is ever completely still."""
    r = random.Random(12)
    for i in range(14):
        x, y, z = r.uniform(-4, 4), r.uniform(.8, 4), r.uniform(-4, .5)
        d = .08 if outdoors else .035
        Node(o).ball((x + .5 * S(t * 1.3 + i), y + .25 * S(t * 2.1 + i * 2), z),
                     (d * (1.6 + S(t * 14 + i)), d, d), r.choice(["ffe86a", "ff9ad0", "9ae8ff"]), glow=1.15)

def frame_bytes(i, k, frames, marks, t0, level=None):
    fn = SHOTS[i][0]
    lt, dur = k / FPS, frames / FPS
    talk = any(a - .05 <= lt <= b + .05 for a, b, _ in marks)
    world.MOUTH = level
    boxes = []
    (base, top, low, sun, fog, amb), eye, tgt = fn(boxes, t0 + lt, lt, lt / dur, talk)
    life(boxes, t0 + lt, sum(top) > .7)
    eye, tgt = camera(fn, eye, tgt, t0 + lt, lt, dur)
    boxes = base + boxes
    cam = (*eye, *tgt, math.radians(50), *top, *low, sun, fog, amb)
    return struct.pack("i16f", len(boxes), *cam) + np.asarray(boxes, np.float32).tobytes()

def shot_frame(ray, i, k, frames, marks, t0, audio=None):
    level = None
    if audio is not None and np.abs(audio).max() > 0:
        a = audio[k * SR // FPS:(k + 1) * SR // FPS]
        level = float(min(1, np.sqrt(np.mean(a ** 2)) / .18)) if len(a) else 0.0
    ray.stdin.write(frame_bytes(i, k, frames, marks, t0, level)); ray.stdin.flush()
    img = glow(np.frombuffer(ray.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3))
    said = [(a, w) for a, _, w in marks if a <= k / FPS]
    if said: caption(img, said[-1][1], k / FPS - said[-1][0])
    return img

def tracer():
    return subprocess.Popen(["./render", str(W), str(H)], stdin=subprocess.PIPE, stdout=subprocess.PIPE)

if __name__ == "__main__":
    subprocess.run("gcc -O3 -march=native -ffast-math -fopenmp render.c -o render -lm", shell=True, check=True)
    data = voices()
    starts = np.cumsum([0] + [d[0] for d in data])
    total = starts[-1]
    print("seconds", total / FPS, flush=True)
    if sys.argv[1] == "stills":
        import cv2, time
        ray = tracer(); t = time.time()
        pick = [0, 2, 3, 4, 6, 7, 8, 10, 11, 12, 16, 17, 18, 21, 23]
        sheet = [cv2.resize(shot_frame(ray, i, int(data[i][0] * .6), data[i][0], data[i][1], starts[i] / FPS), (360, 640), interpolation=cv2.INTER_AREA) for i in pick]
        print("per frame", (time.time() - t) / len(pick))
        cv2.imwrite("sheet.jpg", cv2.cvtColor(np.vstack([np.hstack(sheet[i:i + 5]) for i in range(0, 15, 5)]), cv2.COLOR_RGB2BGR))
    else:
        mix(data)
        ray = tracer()
        for i, (frames, marks, _) in enumerate(data):
            if os.path.exists(f"build/s{i}.mp4"): continue
            out = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
                f"build/tmp.mp4"], stdin=subprocess.PIPE)
            for k in range(frames):
                out.stdin.write(shot_frame(ray, i, k, frames, marks, starts[i] / FPS, data[i][2]).tobytes())
            out.stdin.close()
            if out.wait() == 0: os.replace("build/tmp.mp4", f"build/s{i}.mp4")
            print("shot", i, "done", flush=True)
        open("build/list.txt", "w").write("".join(f"file 's{i}.mp4'\n" for i in range(len(SHOTS))))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", "build/list.txt", "-i", "build/mix.wav",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", "grug.mp4"], check=True)
        print("DONE", flush=True)
