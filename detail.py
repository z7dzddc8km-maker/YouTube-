"""Set dressing: makes the sets feel lived in. Glowing things stay well behind the characters."""
import math, random
import film as f
from world import Node, rgb
S, C = math.sin, math.cos

def tufts(n, t, cols, count=240, seed=5):
    r = random.Random(seed)
    for i in range(count):
        x, z = r.uniform(-8, 8), r.uniform(-9, 5)
        if abs(x) < 1.6 and -.6 < z < 1.4: continue            # keep the acting spot clean
        sway = .18 * S(t * 2.2 + x * .9 + z * .6)
        for k in (-1, 0, 1):
            n.box((x + k * .07 + sway * .08, .13, z), (.045, r.uniform(.14, .27), .055), r.choice(cols), r=.015, roll=sway + k * .3)

def rocks(n, seed=8):
    r = random.Random(seed)
    for _ in range(26):
        x, z = r.uniform(-7, 7), r.uniform(-8, 4)
        if abs(x) < 1.9 and z > -.8: continue
        d = r.uniform(.2, .7)
        n.box((x, d * .25, z), (d, d * .55, d * .8), r.choice(["7d8090", "696c7c", "90909c"]), r=d * .2, yaw=r.uniform(0, 3))

def flowers(n, t, seed=3):
    r = random.Random(seed)
    for _ in range(70):
        x, z = r.uniform(-7, 7), r.uniform(-8, 4)
        if abs(x) < 1.5 and -.5 < z < 1.2: continue
        h = r.uniform(.2, .42); sx = .05 * S(t * 2 + x)
        n.box((x, h / 2, z), (.035, h, .035), "3f8f3a", r=.01)
        n.ball((x + sx, h, z), (.16, .11, .16), r.choice(["ffffff", "ffd93a", "ff6fae", "b57bff", "ff7a3d"]))
        n.ball((x + sx, h + .06, z), (.06, .05, .06), "ffe25a")

def shrooms(n, seed=11):
    r = random.Random(seed)
    for _ in range(16):
        x, z = r.choice((-1, 1)) * r.uniform(2.2, 6), r.uniform(-7, 1)
        h = r.uniform(.18, .4)
        n.box((x, h / 2, z), (.09, h, .09), "e8e0cc", r=.03)
        n.ball((x, h, z), (h * 1.1, h * .6, h * 1.1), "7ae8ff" if r.random() < .5 else "d98cff", glow=1.0)

def cave(n, x, z, t, night):
    rock, dk = ("4c4a62", "1a1424") if night else ("9a8f86", "3a2f2a")
    for dx, dy, d in ((-1.7, .7, 2.2), (1.7, .7, 2.3), (0, 2.3, 2.9), (-1.1, 1.9, 2.0), (1.2, 1.9, 1.9)):
        n.box((x + dx, dy, z), (d, d * .85, d * .8), rock, r=d * .3, roll=dx * .12)
    n.box((x, .85, z + .75), (1.8, 1.8, .5), dk, r=.7)
    for i in range(3):                                       # paintings on the rock
        n.box((x - 1.9 + i * .32, 1.25 + .08 * (i % 2), z + 1.0), (.2, .1, .04), "c9502e", r=.02)
        for k in (-.07, .07): n.box((x - 1.9 + i * .32 + k, 1.13 + .08 * (i % 2), z + 1.0), (.04, .14, .04), "c9502e", r=.01)
    f.fire(n.out, x + 2.0, z + 1.6, t)
    for i in range(7):                                       # smoke and embers
        q = (t * .35 + i / 7) % 1
        d = .18 + q * .5
        n.ball((x + 2.0 + .35 * S(q * 6 + i), 1.6 + q * 3, z + 1.4), (d, d * .8, d), "55566e" if night else "d8d4d0", glow=.75 if night else .95)

def critters_night(n, t):
    ox, oy = -2.0, 4.0                                       # owl on a branch
    n.box((ox, oy - .5, -4), (1.8, .16, .16), "4a2f22", r=.06)
    n.ball((ox, oy, -3.9), (.75, .9, .6), "8a6a52")
    blink = (t % 2.3) < .14
    for k in (-1, 1):
        n.ball((ox + k * .16, oy + .14, -3.6), (.27, .03 if blink else .27, .08), "ffe23a", glow=1.05)
        if not blink: n.ball((ox + k * .16 + .03 * S(t), oy + .14, -3.54), (.1, .1, .05), "101010")
        n.box((ox + k * .24, oy + .48, -3.9), (.14, .26, .12), "6a4e3c", r=.05, roll=-k * .4)
    for i in range(5):                                       # bats
        x = ((t * 1.7 + i * 3.3) % 16) - 8; y = 4.9 + .5 * S(t * 3 + i) + i * .22; flap = .7 * S(t * 17 + i)
        n.ball((x, y, -8), (.22, .18, .18), "1c1430", glow=.9)
        for k in (-1, 1): n.box((x + k * .24, y + .12 * flap, -8), (.36, .05, .2), "1c1430", r=.02, glow=.9, roll=k * flap)
    for i in range(22):                                      # fireflies, far behind
        r = random.Random(100 + i); x, y, z = r.uniform(-7, 7), r.uniform(.4, 3.4), r.uniform(-8, -3)
        d = .045 + .025 * S(t * 4 + i)
        n.ball((x + .4 * S(t + i), y + .25 * S(t * 1.7 + i), z), (d, d, d), "e8ff7a", glow=1.15)

def mammoth(n, x, z, t):
    br, tusk = "7a4a30", "f4ecd8"
    bob = .08 * abs(S(t * 4))
    n.box((x, 1.9 + bob, z), (3.0, 2.0, 1.6), br, r=.8)
    n.box((x + 1.7, 2.5 + bob, z), (1.3, 1.5, 1.2), br, r=.55)
    for i, lx in enumerate((-1.0, -.45, .55, 1.1)):
        sw = .28 * S(t * 4 + i * 1.6)
        n.box((x + lx + sw * .4, .6, z + (.35 if i % 2 else -.35)), (.45, 1.3, .45), br, r=.18, roll=sw)
    for k in range(5):
        n.box((x + 2.35 + .06 * k + .1 * S(t * 2) * k / 4, 2.2 - k * .34 + bob, z + .2), (.34 - k * .03, .45, .34), br, r=.14)
    for k in (-1, 1):
        n.box((x + 2.6, 1.75 + bob, z + k * .4), (.9, .13, .13), tusk, r=.06, roll=.35)
    n.ball((x + 1.45, 2.7 + bob, z + .66), (.5, 1.0, .25), "5e3822")
    n.ball((x + 2.15, 2.8 + bob, z + .62), (.14, .14, .08), "140c08")

def sky_day(n, t):
    for i in range(4):
        x = ((t * .45 + i * 5.5) % 22) - 11
        for dx, dy, d in ((0, 0, 1.7), (.9, -.15, 1.2), (-.9, -.2, 1.1)):
            n.ball((x + dx, 6.4 + i * .6 + dy, -17), (d, d * .6, .6), "ffffff", glow=1.0)
    for i in range(6):                                       # birds
        x = ((t * 1.5 + i * .7) % 18) - 9; y = 4.6 + .35 * (i % 3) + .2 * S(t * 2 + i); flap = .6 * S(t * 12 + i)
        for k in (-1, 1): n.box((x + k * .13, y, -10), (.27, .06, .1), "2a2440", r=.02, roll=k * flap)

def night(o, t):
    n = Node(o); tufts(n, t, ["2f7a46", "3b8c4e", "276a40"]); rocks(n); shrooms(n)
    cave(n, 2.9, -7.0, t, True); critters_night(n, t)

def meadow(o, t):
    n = Node(o); tufts(n, t, ["4f9e38", "6cc24a", "8ad455"]); rocks(n); flowers(n, t)
    cave(n, 3.4, -8, t, False); sky_day(n, t)
    mammoth(n, -6.5 + (t % 14) * .5, -10, t)

def bedroom(o, t):
    n = Node(o)
    for y in (3.55, 2.55):                                   # shelf with books and a toy
        n.box((-2.35, y, -2.98), (1.7, .1, .3), "7a4526", r=.03)
        r = random.Random(int(y * 10)); x = -3.1
        while x < -1.75:
            w, h = r.uniform(.09, .18), r.uniform(.36, .6)
            n.box((x, y + h / 2 + .05, -2.98), (w, h, .22), r.choice(["ff5a5a", "ffd23f", "4ad66d", "3fa9ff", "c46bff", "f4f2ff"]), r=.02)
            x += w + .02
    n.box((2.35, 3.2, -3.05), (1.2, 1.6, .06), "ff8a3d", r=.03)        # poster: a mammoth
    n.box((2.3, 3.05, -2.99), (.75, .5, .05), "7a4a30", r=.2); n.box((2.72, 3.22, -2.99), (.34, .4, .05), "7a4a30", r=.14)
    n.ball((2.1, 1.99, -2.35), (.5, .5, .16), "f4f2ff", glow=.95)      # alarm clock, 2 o'clock
    n.box((2.1, 2.07, -2.25), (.035, .17, .02), "101010", r=0)
    n.box((2.17, 2.03, -2.25), (.14, .035, .02), "101010", r=0, roll=.55)
    br = 1 + .06 * S(t * 2.4)                                          # sleeping cat on the bed
    n.ball((-1.2, 1.22, -1.55), (.8, .42 * br, .55), "f0a04a")
    n.ball((-.82, 1.32, -1.35), (.38, .34, .34), "f0a04a")
    for k in (-.11, .11): n.box((-.82 + k, 1.52, -1.35), (.1, .16, .08), "f0a04a", r=.03, roll=-k * 3)
    n.box((-1.65, 1.15 + .05 * S(t * 3), -1.3), (.55, .12, .12), "d8862f", r=.05, roll=.2 * S(t * 3))
    for k in (0, .45):                                                 # sneakers
        n.box((1.45 + k, .13, -1.3 + k * .3), (.3, .2, .55), "e8425a", r=.09, yaw=.4)
        n.box((1.45 + k, .05, -1.3 + k * .3), (.34, .08, .6), "ffffff", r=.03, yaw=.4)
    n.box((3.4, .35, -2.4), (.6, .7, .6), "c4604a", r=.1)              # plant
    for i in range(9):
        a = i * .7
        n.ball((3.4 + .4 * S(a), 1.0 + .12 * i + .03 * S(t * 2 + i), -2.4 + .25 * C(a)), (.45, .2, .35), "2f9a48")
