"""Video: why being left on read hurts. Reuses film.py without changing it.

    python3 leftonread.py full            make "leftonread.mp4" (needs internet for the voice)
    python3 leftonread.py stills --test   test pictures (sheet.jpg)
"""
import math, os, random, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import film, world
from world import Node, rgb
from film import FPS, H, W, SR, S, GRUG, GUY, man, fire, table, ease, lerp

TARGET = 105.0                                   # seconds: 1 min 45
SKIN = "c8865a"
OONA = dict(shirt=SKIN, pants="b5483a", skin=SKIN, hair="8a3a18", shoes=SKIN, bend=True)
SAD = dict(GRUG, lid=.4, noclub=True)
NOCLUB = dict(GRUG, noclub=True)
EAST, WEST = math.pi / 2, -math.pi / 2

def oona(o, x, z, t, lt, yaw, action="talk", talk=False, mood="happy"):
    man(o, OONA, x, z, t, lt, yaw, action, mood, talk, seed=4)
    n = Node(o, (x, 0, z), world.rot(yaw))
    n.box((0, 1.15, 0), (.92, .8, .52), "b5483a", r=.1)                  # dress
    n.box((0, 2.05, -.42), (.8, .95, .26), "8a3a18", r=.12)              # long hair
    n.ball((0, 2.88, -.08), (.42, .36, .42), "8a3a18")
    n.ball((.24, 2.72, .3), (.18, .18, .12), "ffd23f", glow=.95)

def fish(o, x, y, z, col="7ab8d8"):
    n = Node(o, (x, y, z))
    n.ball((0, 0, 0), (.62, .3, .18), col)
    n.box((-.36, 0, 0), (.18, .28, .06), col, r=.02, roll=.4)
    n.ball((.18, .05, .09), (.08, .08, .04), "101010")

def steve(o, x, y, z, s=1.0):
    n = Node(o, (x, y, z))
    n.box((0, .38 * s, 0), (.95 * s, .76 * s, .7 * s), "9096a8", r=.3 * s)
    for k in (-1, 1):
        n.ball((k * .18 * s, .48 * s, .35 * s), (.2 * s, .2 * s, .06), "ffffff", glow=.97)
        n.ball((k * .17 * s, .47 * s, .39 * s), (.09 * s, .09 * s, .03), "17110e", glow=.6)
    n.box((0, .24 * s, .36 * s), (.26 * s, .035 * s, .03), "3a3c48", r=.01)

def bee(o, x, y, z, t):
    n = Node(o, (x + .12 * S(t * 11), y + .09 * S(t * 17), z))
    n.ball((0, 0, 0), (.3, .22, .22), "ffd23f", glow=1.05)
    n.box((0, 0, 0), (.07, .23, .23), "17110e", r=.03)
    for k in (-1, 1): n.ball((k * .06, .15, 0), (.14, .1 + .06 * S(t * 40), .05), "e8f4ff", glow=1.1)

def bird(o, x, y, z, t):
    n = Node(o, (x, y, z))
    n.ball((0, .16, 0), (.4, .32, .3), "3fa9ff")
    n.ball((-.17, .38, 0), (.25, .25, .25), "3fa9ff")
    n.box((-.33, .37, 0), (.14, .07, .08), "ffb01a", r=.02)
    n.ball((-.22, .42, .11), (.06, .06, .04), "101010")
    n.box((.25, .2, 0), (.24, .07, .14), "2f6fd0", r=.02, roll=.5)

def river(dusk=False, rx=0.0):
    o, top, low, sun, fog, amb = film.meadow(dusk)
    n = Node(o)
    n.box((rx, .02, -8), (1.7, .06, 30), "2f8fe0", r=0)
    for i in range(16):
        n.box((rx + .4 * S(i * 3), .07, 5 - (i * 1.7 + CUR["t"] * 1.2) % 24), (.5, .02, .09), "bfe6ff", r=.01, glow=1.02)
    return o, top, low, sun, fog, amb

def hill():
    o, top, low, sun, fog, amb = film.meadow(True)
    Node(o).ball((3.4, -1.2, -2.5), (10, 7, 6), "4c8a3a")
    return o, top, low, sun, fog, amb

CUR = {"t": 0.0}

# ---------- shots ----------
def bedroom_phone(action, mood, look=GUY):
    def f(o, t, lt, p, talk):
        man(o, look, -.55, 0, t, lt, .2, action, mood, False)
        film.phone(o, .3, 1.7, .8, t)
        return world.bedroom(), (lerp(-.6, .5, p), 2.5, lerp(8.4, 7.4, p)), (0, 2.2, 0)
    return f

def been_there(o, t, lt, p, talk):
    man(o, GRUG, 0, 0, t, lt, .15, "point", "happy", False)
    return river(rx=2.6), (lerp(-1.2, .4, ease(p)), 2.5, lerp(9.6, 7.6, ease(p))), (0, 1.8, 0)

def banks(o, t, lt, grug_action, oona_x, oona_yaw, oona_action, talk):
    man(o, GRUG, -1.9, .3, t, lt, 1.0, grug_action, "happy", talk)
    oona(o, oona_x, .3, t, lt, oona_yaw, oona_action)

def wave_shot(o, t, lt, p, talk):
    banks(o, t, lt, "wave", 1.9, -.9, "talk", talk)
    return river(), (lerp(-.4, .4, p), 3.0, 11.5), (0, 1.7, 0)

def walks_off(o, t, lt, p, talk):
    go = ease((p - .5) / .5)
    banks(o, t, lt, "wave", 1.9 + 2.2 * go, -.9 if p < .5 else EAST, "talk" if p < .5 else "walk", False)
    return river(), (0, 3.0, 11.5), (0, 1.7, 0)

def arm_down(o, t, lt, p, talk):
    a = lerp(2.7, 1.25, ease(p / .7))
    x, z = -.8, .5
    man(o, dict(GRUG, noclub=True, swing=(a, 0)), x, z, t, lt, EAST, "talk", "happy", False)
    k = ease((p - .3) / .3)
    bird(o, lerp(2.4, x + .72, k), lerp(4.2, 1.72, k), lerp(z, z + .62, k), t)
    return river(rx=2.6), (0, 2.6, 8.2), (0, 1.9, 0)

def alone_rock(o, t, lt, p, talk):
    man(o, SAD, -.55, .3, t, lt, .2, "talk", "angry", talk)
    steve(o, 1.05, 0, .6)
    return river(True, 2.9), (lerp(-.5, .3, p), 2.4, lerp(8.6, 7, p)), (0, 1.6, 0)

def outcast(o, t, lt, p, talk):
    fire(o, 1.9, -1.8, t)
    for i, x in enumerate((1.0, 2.9)): man(o, NOCLUB if i else OONA, x, -2.6, t, lt, .2 - i * .5, "talk", "happy", False, seed=i * 3)
    man(o, SAD, -1.5, .9, t, lt, -.3, "think", "angry", False)
    return film.night(), (lerp(.7, -.5, p), 2.8, lerp(10.5, 9.2, p)), (0, 1.5, -.5)

def alarm(o, t, lt, p, talk):
    man(o, SAD, -.2, .4, t, lt, .2, "talk", "scared", False)
    d = .55 + .14 * S(t * 12)
    Node(o).ball((-.2, 3.7, .4), (d, d, d), "ff3b30", glow=1.25)
    fire(o, 1.8, -.5, t)
    return film.night(), (0, 2.8, lerp(9.4, 8, p)), (0, 2.0, 0)

def bundle(o, x, y, z):
    n = Node(o, (x, y, z))
    n.box((0, 0, 0), (.13, 1.5, .13), "7a4a25", r=.04, roll=.7)
    n.ball((-.55, .55, 0), (.75, .65, .65), "e39a35")
    n.ball((-.4, .72, .3), (.2, .15, .08), "5a3418")

def packs(o, t, lt, p, talk):
    man(o, GRUG, -.7, .4, t, lt, .3, "talk", "angry", False)
    bundle(o, -1.35, 1.9, .1)
    steve(o, .9, 0, .6)
    return hill(), (lerp(-.6, .4, p), 2.8, lerp(9.8, 8.6, p)), (0, 1.6, 0)

def uphill(o, t, lt, p, talk):
    up = ease(p / .6)
    man(o, GRUG, lerp(-.4, 1.0, up), .6, t, lt, EAST if p < .6 else -.5, "walk" if p < .6 else "talk", "happy", False,
        y=lerp(.2, 1.0, up))
    oona(o, lerp(-4.2, -1.5, ease(p / .9)), 1.0, t, lt, EAST, "run" if p < .9 else "wave", talk)
    return hill(), (0, 3.2, 11.5), (0, 1.9, 0)

def fish_sorry(o, t, lt, p, talk):
    oona(o, -.3, .4, t, lt, .15, "talk", talk)
    for k in (-1, 1): fish(o, -.3 + k * .72, 1.35, 1.15, "7ab8d8" if k < 0 else "f2a05a")
    bee(o, -1.2 + .5 * S(t * 2), 3.1, .6, t)
    return hill(), (lerp(.5, -.5, p), 2.5, lerp(8.8, 7.4, p)), (0, 1.9, 0)

def oh(o, t, lt, p, talk):
    man(o, NOCLUB, 0, .4, t, lt, 0, "talk", "scared" if lt < .6 else "happy", False)
    steve(o, .95, 0, .9, .8)
    return hill(), (0, 2.4, lerp(7.4, 5.8, ease(lt / .5))), (0, 2.1, 0)

def street_walk(x0, x1, hold=None):
    def f(o, t, lt, p, talk):
        x = lerp(x0, x1, p)
        man(o, GUY, x, .6, t, lt, EAST * .85, "walk", "happy", False)
        return world.street(False), (x * .6, 2.8, 9.6), (x * .6, 1.9, 0)
    return f

def reasons(o, t, lt, p, talk):
    man(o, GUY, 0, .6, t, lt, 0, "think", "happy", False)
    if p > .05:                                          # car
        n = Node(o, (-1.45, 3.35, .4))
        n.box((0, 0, 0), (.95, .34, .4), "e8425a", r=.12); n.box((-.05, .27, 0), (.5, .3, .38), "a8d6f4", r=.1)
        for k in (-.28, .28): n.ball((k, -.2, .2), (.24, .24, .14), "23252e")
    if p > .4:                                           # work bag
        n = Node(o, (0, 3.75, .4))
        n.box((0, 0, 0), (.85, .55, .3), "8a572e", r=.08); n.box((0, .36, 0), (.34, .18, .12), "4a2c14", r=.05)
    if p > .7: bee(o, 1.45, 3.4, .5, t)
    return world.street(False), (lerp(-.4, .4, p), 2.9, 10.2), (0, 2.2, 0)

def three(o, t, lt, p, talk):
    man(o, GUY, -.6, .5, t, lt, .35, "point", "happy", False)
    for i in range(3):
        if p > .25 + i * .2:
            Node(o).box((.85, 1.3 + i * .8, .4), (.6, .6, .2), "4ad66d", r=.12, glow=1.12)
    return world.street(False), (lerp(.5, -.3, p), 2.8, 9.4), (0, 2.0, 0)

def snack(o, t, lt, p, talk):
    x = lerp(-1.2, .8, p)
    man(o, GUY, x, .6, t, lt, .5, "walk", "happy", False)
    for y, col in ((1.62, "e8b866"), (1.5, "4ad66d"), (1.38, "e8b866")):
        Node(o).box((x + .5, y, 1.25), (.6, .12, .4), col, r=.05)
    return film.meadow(), (x * .5, 2.6, 8.8), (x * .5, 1.8, 0)

def supper(o, t, lt, p, talk):
    fire(o, 0, .9, t)
    man(o, NOCLUB, -1.5, .3, t, lt, .7, "talk", "happy", False)
    oona(o, 1.5, .3, t, lt, -.7)
    for x in (-1.05, 1.05): fish(o, x, 1.3, 1.0, "f2a05a")
    steve(o, 0, 0, 2.3, .7)
    return film.night(), (lerp(-.6, .6, p), 2.8, lerp(10.4, 9.2, p)), (0, 1.5, 0)

def steve_close(o, t, lt, p, talk):
    steve(o, 0, 0, .8, 1.3)
    fire(o, 2.2, -.8, t)
    return film.night(), (0, 1.4, lerp(6.4, 4.2, p)), (0, .8, .8)

def personally(o, t, lt, p, talk):
    man(o, SAD, -.8, .4, t, lt, .9, "think", "angry", False)
    steve(o, .7, 0, 1.0, .9)
    return film.night(), (0, 2.3, lerp(8.6, 7, p)), (0, 1.5, 0)

lines = [l.split(". ", 1)[1] for l in open("scripts/grug-left-on-read.md", encoding="utf-8").read()
         .split("## Fact and story")[0].splitlines() if l[:1].isdigit()]
assert len(lines) == 24, len(lines)
scenes = [bedroom_phone("talk", "happy"), bedroom_phone("think", "happy"), bedroom_phone("think", "scared"),
          been_there, wave_shot, walks_off, arm_down, alone_rock,
          outcast, alarm, bedroom_phone("talk", "happy"), bedroom_phone("think", "angry", dict(GUY, lid=.35)),
          packs, uphill, fish_sorry, oh,
          street_walk(-1.6, 1.6), reasons, three, snack, bedroom_phone("point", "happy"),
          supper, steve_close, personally]
film.SHOTS = list(zip(scenes, lines))

# mouths move only for the character's own quoted words (shot index: speaker is given talk)
SPEAKS = (4, 7, 13, 14)

def own_line(i, t, marks):
    if i not in SPEAKS: return False
    flags = [n % 2 == 1 for n, part in enumerate(film.SHOTS[i][1].split('"')) for _ in part.split()]
    return any(q and a <= t <= b + .04 for q, (a, b, _) in zip(flags, marks))

_frame = film.frame_bytes
def frame_bytes(i, k, frames, marks, t0, level=None):
    CUR["t"] = t0 + k / FPS
    if not own_line(i, k / FPS, marks): level = 0.0
    elif level is None: level = .6 if (k // 3) % 2 else .2
    return _frame(i, k, frames, marks, t0, level)
film.frame_bytes = frame_bytes
film.CUTS = ((1.2, 0.0, 0.0), (1.08, .15, .1), (1.28, -.14, 0.0), (1.12, -.16, .05))
film.WIDE = tuple(scenes)

# ---------- phone messages drawn over Dave's shots ----------
FONT = ImageFont.truetype("fonts/Poppins-Bold.ttf", 54)
SMALL = ImageFont.truetype("fonts/Poppins-Bold.ttf", 38)

def chat(img, title, bubbles, status):
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    bottom = 250 + 135 * len(bubbles) + (80 if status else 20)
    d.rounded_rectangle((90, 130, W - 90, bottom), 46, fill=(20, 22, 32))
    d.text((W // 2, 185), title, font=SMALL, fill=(170, 176, 196), anchor="mm")
    for n, text in enumerate(bubbles):
        y = 240 + 135 * n
        w = d.textlength(text, font=FONT) + 80
        d.rounded_rectangle((W - 130 - w, y, W - 130, y + 108), 50, fill=(38, 132, 255))
        d.text((W - 130 - w / 2, y + 54), text, font=FONT, fill=(255, 255, 255), anchor="mm")
    if status: d.text((W - 140, bottom - 45), status, font=SMALL, fill=(170, 176, 196), anchor="rm")
    return np.array(im)

_shot = film.shot_frame
def shot_frame(ray, i, k, frames, marks, t0, audio=None):
    img = _shot(ray, i, k, frames, marks, t0, audio)
    p = k / frames
    if i == 0:
        read = any("read" in w.lower() and a <= k / FPS for a, _, w in marks)
        img = chat(img, "Sam", ["Free Saturday?"], "Read" if read else "Delivered")
    elif i in (1, 2): img = chat(img, "Sam", ["Free Saturday?"], "Read")
    elif i in (10, 11):
        said = ["Hey all!", "Who's in?", "Hello?"]
        img = chat(img, "Group chat", said[:1 + min(2, int(p * 3))] if i == 10 else said, "No replies")
    elif i == 20: img = chat(img, "Sam", ["Still keen for Sat?"], "Sent")
    return img
film.shot_frame = shot_frame

# ---------- length ----------
def fit(data):
    """Hold the film at TARGET seconds whatever speed the voice service speaks at."""
    total = sum(d[0] for d in data) / FPS
    if total > TARGET + 1:                               # speak a bit faster, pitch unchanged
        r = min(total / TARGET, 1.15)
        out = []
        for frames, marks, seg in data:
            p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                                "-af", f"atempo={r:.4f}", "-f", "f32le", "-"], input=seg.tobytes(), capture_output=True, check=True)
            n = math.ceil(len(p.stdout) / 4 * FPS / SR)
            a = np.zeros(n * SR // FPS, np.float32); s = np.frombuffer(p.stdout, np.float32); a[:len(s)] = s[:len(a)]
            out.append((n, [(x / r, y / r, w) for x, y, w in marks], a))
        return out
    short = max(0, int((TARGET - total) * FPS))          # otherwise let the pictures breathe
    out = []
    for i, (frames, marks, seg) in enumerate(data):
        extra = short // len(data) + (i < short % len(data))
        out.append((frames + extra, marks, np.concatenate([seg, np.zeros(extra * SR // FPS, np.float32)])))
    return out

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
    mel = [440, 0, 523, 659, 0, 587, 523, 0, 392, 0, 440, 523, 0, 494, 440, 0]
    t, k = 0.0, 0
    while t < n / SR - .3:
        if starts[7] <= t < starts[12]:                   # lonely part: slow and soft
            if k % 4 == 0: add(music, t, note((220, 196, 175, 196)[k // 4 % 4], .9), .3)
        else:
            if k % 8 in (0, 3, 4): add(music, t, kick(64 if k % 8 == 0 else 88), .5)
            if k % 8 in (2, 6): add(music, t, hiss(.12, 35), .13)
            add(music, t, hiss(.05, 90), .06 if k % 2 else .03)
            if mel[k % 16]: add(music, t, note(mel[k % 16]), .15)
            if k % 4 == 0: add(music, t, note(110 if k % 8 == 0 else 131, .5), .28)
        t += .27; k += 1
    add(fx, .2, note(880, .25), .3); add(fx, .32, note(1175, .3), .3)         # message sent
    for shot in (14, 17):                                                     # bee
        a = x(1.0); add(fx, starts[shot] + .2, np.sign(np.sin(2 * np.pi * 190 * a + 4 * np.sin(2 * np.pi * 9 * a))) * np.sin(np.pi * a), .08)
    for i, f in enumerate((523, 659, 784, 1047)): add(fx, starts[14] + i * .09, note(f, .5), .2)
    for shot in range(1, len(data)):
        a = x(.16); add(fx, starts[shot] - .08, g.standard_normal(len(a)) * np.sin(np.pi * a / .16), .045)
    c = np.cumsum(np.insert(np.abs(voice), 0, 0))
    env = (c[np.minimum(np.arange(n) + 1200, n)] - c[np.maximum(np.arange(n) - 1200, 0)]) / 2400
    music *= 1 - .6 * np.clip(env / .05, 0, 1)
    m = np.tanh((voice + music * .5 + fx * .7) * 1.05); m[-SR:] *= np.linspace(1, 0, SR)
    with wave.open("build/lor/mix.wav", "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((m * 30000).astype(np.int16).tobytes())

if __name__ == "__main__":
    subprocess.run("gcc -O3 -march=native -ffast-math -fopenmp render.c -o render -lm", shell=True, check=True)
    os.makedirs("build/lor", exist_ok=True)
    data = fit(film.voices())
    starts = np.cumsum([0] + [d[0] for d in data])
    print("seconds", starts[-1] / FPS, flush=True)
    ray = film.tracer()
    if sys.argv[1] == "stills":
        import cv2
        at = float(sys.argv[sys.argv.index("--at") + 1]) if "--at" in sys.argv else .6
        sheet = [cv2.resize(shot_frame(ray, i, int(d[0] * at), d[0], d[1], starts[i] / FPS), (270, 480),
                            interpolation=cv2.INTER_AREA) for i, d in enumerate(data)]
        rows = [np.hstack(sheet[i:i + 6]) for i in range(0, 24, 6)]
        cv2.imwrite("sheet.jpg", cv2.cvtColor(np.vstack(rows), cv2.COLOR_RGB2BGR))
    else:
        mix(data)
        for i, (frames, marks, audio) in enumerate(data):
            out = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
                f"build/lor/s{i}.mp4"], stdin=subprocess.PIPE)
            for k in range(frames):
                out.stdin.write(shot_frame(ray, i, k, frames, marks, starts[i] / FPS, audio).tobytes())
            out.stdin.close()
            if out.wait(): sys.exit("ffmpeg failed")
            print("shot", i, "done", flush=True)
        open("build/lor/list.txt", "w").write("".join(f"file 's{i}.mp4'\n" for i in range(len(data))))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", "build/lor/list.txt", "-i", "build/lor/mix.wav",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", "leftonread.mp4"], check=True)
        print("DONE", flush=True)
