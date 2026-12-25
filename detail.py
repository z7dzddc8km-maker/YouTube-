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
    n.box((ox, oy - .55, -4), (1.8, .16, .16), "4a2f22", r=.06)
    for dx in (-.7, .75):
        n.ball((ox + dx, oy - .42, -3.9), (.34, .18, .1), "3b8c4e")
    n.ball((ox, oy - .02, -3.9), (.78, .95, .6), "8a6a52")
    n.ball((ox, oy - .14, -3.68), (.52, .6, .3), "c9a880")
    for row, cnt in enumerate((3, 4, 3)):                    # chest feathers
        for i in range(cnt):
            n.ball((ox + (i - (cnt - 1) / 2) * .11, oy - .05 - row * .13, -3.52), (.09, .11, .04), "8a6248")
    blink = (t % 2.3) < .14
    for k in (-1, 1):
        n.ball((ox + k * .4, oy - .08 + .03 * S(t * 2), -3.85), (.24, .68, .36), "6a4e3c", roll=k * .18)
        for j in range(3): n.ball((ox + k * (.42 + .02 * j), oy - .22 - j * .1, -3.66), (.11, .2, .06), "57402f", roll=k * .3)
        n.ball((ox + k * .17, oy + .18, -3.64), (.38, .4, .14), "e6d2ac")
        n.ball((ox + k * .16, oy + .18, -3.55), (.25, .03 if blink else .25, .08), "ffd21a", glow=1.05)
        if not blink:
            n.ball((ox + k * .16 + .03 * S(t), oy + .18, -3.5), (.12, .13, .05), "101010")
            n.ball((ox + k * .13 + .03 * S(t), oy + .22, -3.47), (.04, .04, .02), "ffffff", glow=1.1)
        n.box((ox + k * .2, oy + .38, -3.6), (.3, .07, .08), "57402f", r=.02, roll=k * .4)
        n.box((ox + k * .27, oy + .52, -3.9), (.13, .3, .12), "6a4e3c", r=.05, roll=-k * .45)
        for j in (-.07, 0, .07): n.box((ox + k * .17 + j, oy - .5, -3.72), (.045, .12, .12), "e8a030", r=.015)
    n.box((ox, oy + .06, -3.5), (.1, .15, .1), "e8a030", r=.04)
    for i in range(5):                                       # bats
        x = ((t * 1.7 + i * 3.3) % 16) - 8; y = 4.9 + .5 * S(t * 3 + i) + i * .22; flap = .7 * S(t * 17 + i)
        n.ball((x, y, -8), (.22, .18, .18), "1c1430", glow=.9)
        for k in (-1, 1): n.box((x + k * .24, y + .12 * flap, -8), (.36, .05, .2), "1c1430", r=.02, glow=.9, roll=k * flap)
    for i in range(22):                                      # fireflies, far behind
        r = random.Random(100 + i); x, y, z = r.uniform(-7, 7), r.uniform(.4, 3.4), r.uniform(-8, -3)
        d = .045 + .025 * S(t * 4 + i)
        n.ball((x + .4 * S(t + i), y + .25 * S(t * 1.7 + i), z), (d, d, d), "e8ff7a", glow=1.15)

def mammoth(n, x, z, t):
    br, dk, lt, tusk = "7a4a30", "57331f", "946040", "f6eeda"
    bob = .08 * abs(S(t * 4))
    n.box((x, 1.9 + bob, z), (3.0, 2.0, 1.6), br, r=.8)
    n.ball((x + .55, 2.75 + bob, z), (1.9, 1.3, 1.45), br)                       # shoulder hump
    n.box((x + 1.7, 2.5 + bob, z), (1.3, 1.5, 1.2), br, r=.55)
    n.ball((x + 1.7, 3.3 + bob, z), (1.0, .7, 1.0), br)                          # domed head
    rnd = random.Random(21)
    for i in range(120):                                                         # shaggy coat: soft overlapping locks
        fx = rnd.uniform(-1.3, 1.2); sw = .1 * S(t * 5 + i); yy = rnd.uniform(1.0, 2.1)
        n.ball((x + fx + sw * .3, yy + bob, z + .74 + rnd.uniform(-.02, .05) - .12 * (yy > 1.8)), (.2, rnd.uniform(.4, .65), .16),
               br if i % 3 else rnd.choice((dk, lt)), roll=sw + rnd.uniform(-.12, .12))
    for i in range(9):
        n.box((x + 1.25 + i * .11, 3.65 + .05 * S(i * 3) + bob, z + .1 * S(i * 5)), (.1, .34, .1), dk, r=.04, roll=.5 - i * .12)
    for i, lx in enumerate((-1.0, -.45, .55, 1.1)):
        sw = .28 * S(t * 4 + i * 1.6); px, pz = x + lx + sw * .4, z + (.35 if i % 2 else -.35)
        n.box((px, .62, pz), (.46, 1.25, .46), br, r=.18, roll=sw)
        fx = px + sw * .6
        n.box((fx, .14, pz), (.54, .26, .54), dk, r=.11)
        for k in (-.15, 0, .15): n.ball((fx + k, .09, pz + .27), (.13, .12, .07), "e8dcc0")
    for k in range(9):                                                           # ringed, curling trunk
        curl = max(0, k - 5) * .17; sway = .14 * S(t * 2) * k / 8
        n.ball((x + 2.3 + .05 * k + sway + curl, 2.45 - k * .22 + max(0, k - 6) * .2 + bob, z + .18),
               (.46 - k * .028, .34, .46 - k * .028), br if k % 2 else lt)
    for k in (-1, 1):                                                            # curved tusks
        pts = ((2.25, 1.9), (2.55, 1.6), (2.92, 1.45), (3.28, 1.52), (3.52, 1.78), (3.6, 2.08))
        for j in range(26):                                   # closely packed so each tusk reads as one curve
            q = j / 25 * 5; i0 = min(int(q), 4); u = q - i0
            dx, dy = (pts[i0][c] * (1 - u) + pts[i0 + 1][c] * u for c in (0, 1))
            d = .24 - j * .0065
            n.ball((x + dx, dy + bob, z + .18 + k * (.42 + j * .006)), (d, d, d), tusk)
    flap = .12 * S(t * 3)
    n.ball((x + 1.3 + flap, 2.65 + bob, z + .68), (.62, 1.05, .22), dk)
    n.ball((x + 1.33 + flap, 2.62 + bob, z + .76), (.38, .7, .14), "a8705a")
    blink = (t % 3.1) < .13
    n.ball((x + 2.15, 2.85 + bob, z + .62), (.24, .04 if blink else .2, .1), "fff4e0", glow=.95)
    if not blink:
        n.ball((x + 2.18, 2.84 + bob, z + .68), (.12, .13, .05), "20120a", glow=.9)
        n.ball((x + 2.21, 2.88 + bob, z + .71), (.04, .04, .02), "ffffff", glow=1.05)
    n.box((x + 2.13, 3.03 + bob, z + .66), (.36, .09, .1), dk, r=.03, roll=-.25)
    sw = .25 * S(t * 3.5)
    n.box((x - 1.62, 1.9 + sw * .3, z), (.14, .9, .14), br, r=.06, roll=-.5 + sw)
    n.ball((x - 1.85 + sw * .4, 1.45, z), (.26, .4, .24), dk)

def tiger(o, x, z, t, heading, speed=1.0):
    """Sabre-tooth: the old tiger body plus a proper face, stripes, paws and fur."""
    ph = t * 13 * speed
    root = Node(o, (x, abs(S(ph)) * .16 * speed, z), f.rot(heading))
    body = root.joint((0, .95, 0), pitch=.07 * S(ph) * speed)
    org, dk, cream, lt = "f08a1e", "2a1a12", "fff0d4", "ffa83c"
    body.box((0, 0, 0), (.85, .8, 2.1), org, r=.35)
    body.ball((0, .14, .62), (.92, .82, .8), org); body.ball((0, .1, -.68), (.9, .78, .78), org)
    body.box((0, -.3, 0), (.6, .3, 1.7), cream, r=.14)
    for j, zz in enumerate((-.82, -.52, -.2, .12, .44)):                          # tapered stripes
        for k in (-1, 1):
            body.box((k * .415, .12, zz), (.05, .46 - .06 * (j % 2), .1), dk, r=.02, pitch=.25 * (j % 2 * 2 - 1))
            body.box((k * .2, .405, zz + .03), (.36, .05, .09), dk, r=.02, yaw=k * .35)
    for i in range(9):                                                            # hackles
        body.box((0, .47 + .02 * S(t * 9 + i), .8 - i * .18), (.07, .16, .1), lt, r=.03, pitch=-.6)
    for i, (lx, lz) in enumerate(((-.28, .75), (.28, .75), (-.28, -.75), (.28, -.75))):
        sw = S(ph + (0 if lz > 0 else math.pi) + (.5 if lx > 0 else 0)) * .75 * speed
        leg = root.joint((lx, .8, lz), pitch=-sw)
        leg.ball((0, -.08, 0), (.36, .5, .44), org)
        leg.box((0, -.38, 0), (.25, .64, .28), org, r=.12)
        for yy in (-.3, -.47): leg.box((0, yy, 0), (.28, .06, .31), dk, r=.02)
        leg.box((0, -.72, .08), (.34, .18, .42), cream, r=.08)
        for k in (-.1, 0, .1):
            leg.ball((k, -.73, .3), (.1, .11, .12), cream)
            leg.box((k, -.77, .36), (.03, .04, .09), "5a5050", r=.01, pitch=.4)
    hd = body.joint((0, .38, 1.2), pitch=-.05 * S(ph), yaw=0 if speed else .25 * S(t * 2))
    hd.box((0, .1, 0), (.95, .82, .72), org, r=.3)
    blink = (t % 2.7) < .12
    for k in (-1, 1):
        hd.ball((k * .36, .58, -.02), (.32, .36, .2), org); hd.ball((k * .36, .57, .07), (.17, .22, .07), "ff9a9a")
        for j in range(3):                                                        # cheek ruff
            hd.box((k * (.5 + .02 * j), -.02 - j * .12, .08), (.24, .09, .12), cream if j else org, r=.03, roll=-k * (.15 + j * .28))
        hd.ball((k * .21, .23, .34), (.27, .04 if blink else .2, .08), "ffe733", glow=1.08)
        if not blink:
            hd.ball((k * .2, .23, .385), (.06, .16, .03), "101010", glow=.5)
            hd.ball((k * .18, .27, .405), (.035, .035, .015), "ffffff", glow=1.1)
        hd.box((k * .22, .38, .36), (.3, .075, .08), dk, r=.03, roll=k * .34)       # angry brows
        hd.box((k * .36, .02, .35), (.2, .045, .05), dk, r=.015, roll=k * .25)
        hd.box((k * .36, .12, .35), (.14, .04, .05), dk, r=.015, roll=k * .5)
        hd.ball((k * .14, -.1, .47), (.32, .25, .2), cream)                        # muzzle pads
        for j in range(3):
            hd.box((k * .42, -.07 - j * .065, .52), (.36, .007, .007), "ffffff", r=.004, roll=k * (.18 - j * .18), glow=.95)
            hd.ball((k * (.1 + .05 * j), -.1 - .02 * (j % 2), .575), (.022, .022, .012), dk)
        for j, (yy, w) in enumerate(((-.25, .085), (-.34, .068), (-.43, .048), (-.5, .03))):   # sabre fangs
            hd.ball((k * .16, yy, .52 - j * j * .012), (w, .15, w), "fff6dc", glow=.93)
    hd.box((0, -.3, .3), (.42, .13 + .05 * abs(S(t * 3)), .24), "7a1e28", r=.05)   # mouth
    hd.box((0, -.4 - .03 * abs(S(t * 3)), .3), (.38, .11, .28), cream, r=.05)
    for k in (-.09, .09): hd.box((k, -.32, .45), (.045, .09, .03), "fffdf0", r=.012)
    hd.ball((0, .02, .57), (.2, .13, .09), "e06a7a")
    for k, h in ((0, .34), (-.14, .26), (.14, .26)):
        hd.box((k, .48, .34), (.06, h * .6, .05), dk, r=.02, roll=-k * 2)
    seg = body.joint((0, .2, -1.0), pitch=-.5 + .25 * S(t * 7), yaw=.4 * S(t * 4))
    for j in range(6):                                                             # bendy ringed tail
        seg.box((0, 0, -.13), (.19, .19, .3), dk if j % 2 else org, r=.08)
        seg = seg.joint((0, 0, -.24), pitch=.13 + .06 * S(t * 5 + j), yaw=.16 * S(t * 4 - j * .8))
    seg.ball((0, 0, -.06), (.24, .24, .34), dk)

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
    mammoth(n, -5.6 + (t % 14) * .4, -8.0, t)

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
    org, stripe = "f0a04a", "b86a28"
    n.ball((-1.2, 1.22, -1.55), (.8, .42 * br, .55), org)
    for i in range(3): n.ball((-1.38 + i * .18, 1.24, -1.55), (.07, .435 * br, .57), stripe)
    hx, hy, hz = -.8, 1.34, -1.3
    n.ball((hx, hy, hz), (.4, .34, .34), org)
    for k in (-1, 1):
        n.box((hx + k * .12, hy + .2, hz), (.11, .17, .08), org, r=.03, roll=-k * .4)
        n.box((hx + k * .12, hy + .19, hz + .045), (.05, .09, .02), "ff9a9a", r=.01, roll=-k * .4)
        n.box((hx + k * .085, hy + .02, hz + .172), (.09, .018, .012), "3a2010", r=.005, roll=k * .2)
        n.ball((hx + k * .045, hy - .065, hz + .16), (.11, .08, .07), "fff0dc")
        for j in (-1, 1): n.box((hx + k * .17, hy - .06 + j * .025, hz + .17), (.18, .008, .008), "ffffff", r=.003, roll=k * j * .18)
        n.ball((hx + k * .11 - .05, 1.12, -1.22), (.17, .11, .15), "fff0dc")
    n.ball((hx, hy - .04, hz + .19), (.05, .035, .03), "d8606a")
    n.box((hx - .02, hy + .12, hz + .165), (.03, .09, .012), stripe, r=.005)
    for j in range(5):
        n.ball((-1.55 - j * .08, 1.12 + .05 * S(t * 3 + j * .6) * j / 4, -1.28), (.16, .13, .13), stripe if j % 2 else org)
    for k in (0, .45):                                                 # sneakers
        n.box((1.45 + k, .13, -1.3 + k * .3), (.3, .2, .55), "e8425a", r=.09, yaw=.4)
        n.box((1.45 + k, .05, -1.3 + k * .3), (.34, .08, .6), "ffffff", r=.03, yaw=.4)
    n.box((3.4, .35, -2.4), (.6, .7, .6), "c4604a", r=.1)              # plant
    for i in range(9):
        a = i * .7
        n.ball((3.4 + .4 * S(a), 1.0 + .12 * i + .03 * S(t * 2 + i), -2.4 + .25 * C(a)), (.45, .2, .35), "2f9a48")
