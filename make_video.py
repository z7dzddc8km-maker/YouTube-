"""Turns script.txt into a vertical blocky 3D story video."""
import asyncio, math, os, random, re, struct, subprocess, sys, wave
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 720, 1280, 15
# voice.txt holds the narrator's name, for example en-US-AndrewNeural
VOICE = open("voice.txt").read().strip() if os.path.exists("voice.txt") else "en-US-AndrewNeural"
TEST = "--test" in sys.argv          # silent audio, no internet needed


def rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def box(out, x, y, z, w, h, d, colour, yaw=0.0, glow=0.0, pattern=0):
    out.append((x, y, z, w / 2, h / 2, d / 2, yaw, *rgb(colour), glow, pattern))


def person(out, x, z, yaw, t, mood, shirt, hair, pants="2f4a7a", skin="e8b98a", talking=False):
    """An original block character."""
    c, s = math.cos(yaw), math.sin(yaw)
    bob = math.sin(t * 2.4 + x) * 0.015
    shake = math.sin(t * 45) * 0.012 if mood == "scared" else 0

    def part(lx, ly, lz, w, h, d, col, **kw):
        lx += shake
        box(out, x + c * lx + s * lz, ly + bob, z - s * lx + c * lz, w, h, d, col, yaw=yaw, **kw)

    for side in (-1, 1):
        part(side * .2, .45, 0, .36, .9, .38, pants)
        part(side * .2, .07, .06, .38, .14, .5, "eeeeee")
    part(0, 1.38, 0, .86, .96, .46, shirt, pattern=2)
    for side in (-1, 1):
        up = 0.45 if mood == "happy" and side > 0 and talking else 0
        part(side * .6, 1.38 + up, 0, .3, .9, .34, shirt, pattern=2)
        part(side * .6, .88 + up, 0, .28, .14, .32, skin)
    part(0, 2.27, 0, .8, .76, .7, skin)
    part(0, 2.72, -.03, .88, .22, .8, hair)
    part(0, 2.38, -.36, .88, .62, .14, hair)
    for i, hx in enumerate((-.3, -.05, .22)):
        part(hx, 2.86, .1 - .1 * i, .24, .16, .3, hair)
    blink = (t + x) % 3.3 < .12
    eye = .25 if mood == "scared" else .19
    for side in (-1, 1):
        part(side * .18, 2.32, .355, eye, .03 if blink else eye, .02, "ffffff")
        if not blink:
            part(side * .18, 2.32, .37, .08, .09, .02, "151515")
        lift = {"scared": .03, "angry": -.04}.get(mood, 0)
        part(side * .2, 2.49 + lift * (-side if mood == "angry" else 1) * side, .36, .18, .045, .02, "3a2416")
        if mood == "angry":
            part(side * .1, 2.45, .362, .1, .045, .02, "3a2416")
    open_ = .05 + (.12 * abs(math.sin(t * 13)) if talking else 0)
    if mood == "scared":
        part(0, 2.07, .36, .18, .2, .02, "4a1515")
    elif mood == "happy":
        part(0, 2.08, .36, .24, open_, .02, "4a1515")
        for side in (-1, 1):
            part(side * .15, 2.12, .36, .07, .05, .02, "4a1515")
    else:
        part(0, 2.07, .36, .22, open_, .02, "4a1515")


def creature(out, x, z, t):
    """Tall grey stranger with glowing eyes."""
    sway = math.sin(t * 1.1) * .08
    for side in (-1, 1):
        box(out, x + side * .28, 1.2, z, .2, 2.4, .2, "55565c")
        box(out, x + side * .66 + sway, 2.25, z + .1, .15, 2.2, .15, "55565c")
    box(out, x + sway / 2, 3.05, z, .8, 1.35, .35, "4a4b52")
    box(out, x + sway, 4.15, z + .15, .75, .72, .6, "6a6b72")
    for side in (-1, 1):
        box(out, x + sway + side * .17, 4.22, z + .47, .14, .1, .03, "ff2a20", glow=1.15)
    box(out, x + sway, 3.95, z + .46, .4, .06, .03, "d8d0b0", glow=.8)


# ---------- sets: (boxes, sky top, sky low, sunlight, fog, ambient) ----------
def street(night):
    o, rnd = [], random.Random(3)
    box(o, 0, -.5, 0, 60, 1, 60, "8a8578", pattern=1)
    box(o, 0, .01, 2, 3.4, .02, 30, "44464f")
    for i, col in enumerate(["c4604a", "d9a441", "5f8f8a", "8d6bb0", "c4604a"]):
        x = -8 + i * 4
        hh = 4 + rnd.random() * 2.5
        box(o, x, hh / 2, -6, 3.7, hh, 2, col, pattern=1)
        box(o, x, hh + .15, -6, 4, .3, 2.4, "3b3540")
        for wx in (-.9, .9):
            for wy in (1.3, 2.9):
                lit = night and rnd.random() < .5
                box(o, x + wx, wy, -4.97, .9, 1, .06, "ffd27a" if lit else "9cc4e4", glow=1.0 if lit else 0)
    for x in (-3.2, 3.2):
        box(o, x, 1.6, -2.5, .14, 3.2, .14, "22242a")
        box(o, x, 3.35, -2.5, .42, .36, .42, "ffcf80", glow=1.6 if night else 0)
    if night:
        return o, rgb("050a28"), rgb("1c2c68"), 0.28, .016, .66
    return o, rgb("3d86d8"), rgb("bfdcf2"), .62, .004, .52


def bedroom():
    o = []
    box(o, 0, -.5, 0, 14, 1, 12, "8a5533", pattern=1)
    box(o, 0, 4, -3.2, 14, 8, .4, "3f5c93")
    for x in (-5, 5):
        box(o, x, 4, 0, .4, 8, 12, "37507f")
    box(o, -1.9, .4, -2, 2.2, .6, 1.9, "5a3520")
    box(o, -1.9, .82, -2, 2.1, .3, 1.8, "d8d8e8")
    box(o, -1.6, 1.0, -2, 1.5, .12, 1.85, "3550b0", pattern=2)
    box(o, 1.9, .5, -2.6, .8, 1, .7, "5a3520")
    box(o, 1.9, 1.25, -2.6, .12, .5, .12, "2e6a40")
    box(o, 1.9, 1.62, -2.6, .55, .4, .55, "ffc870", glow=1.6)
    box(o, .2, 3.1, -2.98, 1.8, 1.7, .05, "0b1440", glow=1.0)
    for bx, by, bw, bh in ((0, 0, .1, 1.7), (0, 0, 1.8, .1), (0, .9, 2, .14), (0, -.9, 2, .14)):
        box(o, .2 + bx, 3.1 + by, -2.9, bw, bh, .08, "e8e0d0")
    return o, rgb("101830"), rgb("101830"), 0.08, .0, .78


def forest(night=True):
    o, rnd = [], random.Random(7)
    box(o, 0, -.5, 0, 60, 1, 60, "2c5a34")
    for i in range(26):
        x, z = rnd.uniform(-11, 11), rnd.uniform(-14, -3)
        hh = rnd.uniform(3, 6)
        box(o, x, hh / 2, z, .5, hh, .5, "4a3326", pattern=1)
        for j, size in enumerate((2.3, 1.7, 1.0)):
            box(o, x, hh * .65 + j * .85, z, size, .9, size, "1f4a36", yaw=i * .7)
    for i in range(30):
        box(o, rnd.uniform(-6, 6), .12, rnd.uniform(-3, 5), .1, .24, .1, "3f7a42")
    return o, rgb("040a26"), rgb("122a6a"), .3, .03, .75


SETS = {"street": lambda: street(False), "night": lambda: street(True), "bedroom": bedroom, "forest": forest}


def parse(path):
    """Each line: [set camera mood monster] words. Tags are optional."""
    shots, tags = [], {"set": "street", "cam": "mid", "mood": "happy", "monster": False}
    for i, line in enumerate(l.strip() for l in open(path, encoding="utf-8")):
        if not line or line.startswith("#"):
            continue
        m = re.match(r"\[(.*?)\]\s*(.*)", line)
        words = m.group(2) if m else line
        now = dict(tags, monster=False, cam=("mid", "close", "wide")[len(shots) % 3])
        for tag in (m.group(1).lower().split() if m else []):
            if tag in SETS:
                now["set"] = tags["set"] = tag
            elif tag in ("wide", "mid", "close"):
                now["cam"] = tag
            elif tag in ("happy", "scared", "angry"):
                now["mood"] = tags["mood"] = tag
            elif tag == "monster":
                now["monster"] = True
        if words:
            shots.append((now, words))
    if not shots:
        sys.exit("script.txt has no words in it")
    return shots


async def speak(text, path):
    """Returns [(start, end, word)] and writes the voice to path."""
    words = text.split()
    if TEST:
        n = int(24000 * .36 * len(words))
        with wave.open(path, "wb") as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(24000); f.writeframes(b"\0\0" * n)
        return [(i * .36, (i + 1) * .36, w) for i, w in enumerate(words)]
    import edge_tts
    mp3 = path + ".mp3"
    for attempt in range(6):          # the free voice service sometimes drops a request
        marks = []
        try:
            with open(mp3, "wb") as f:
                async for c in edge_tts.Communicate(text, VOICE, rate="+10%", boundary="WordBoundary").stream():
                    if c["type"] == "audio":
                        f.write(c["data"])
                    elif c["type"] == "WordBoundary":
                        start = c["offset"] / 1e7
                        marks.append((start, start + c["duration"] / 1e7, c["text"]))
            break
        except Exception as e:
            if attempt == 5:
                raise
            print(f"voice failed ({type(e).__name__}), trying again", flush=True)
            await asyncio.sleep(5 * (attempt + 1))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mp3, "-ar", "24000", "-ac", "1", path], check=True)
    if not marks:
        sys.exit("the voice service sent no word timings")
    return marks


def caption(img, word):
    d = ImageDraw.Draw(img)
    size = 86
    while True:
        try:
            font = ImageFont.truetype("DejaVuSans-Bold.ttf", size)
        except OSError:
            font = ImageFont.load_default(size)
        if d.textlength(word, font=font) <= W - 80 or size < 30:
            break
        size -= 6
    d.text((W / 2, H * .72), word, font=font, anchor="mm", fill=(255, 232, 30), stroke_width=8, stroke_fill=(0, 0, 0))


def frame_data(shot, t, p, talking):
    boxes, top, low, sun, fog, amb = SETS[shot["set"]]()
    mood = shot["mood"]
    person(boxes, 0, 0, .12 * math.sin(t * .7), t, mood, "e8782a", "4a2a18", talking=talking)
    if shot["set"] in ("street", "night") and not shot["monster"]:
        person(boxes, -1.9, -1.2, .45, t + 1.3, "happy", "2f8a5a", "151518", pants="3a3a44")
    if shot["monster"]:
        creature(boxes, 1.1, -2.6, t)
    dist, ey, ty = {"wide": (9.5, 3.6, 1.6), "mid": (6.2, 2.4, 1.7), "close": (3.7, 2.3, 2.05)}[shot["cam"]]
    if shot["monster"]:
        dist, ey, ty = max(dist, 7.5), 1.6, 2.4
    dist *= 1 - .09 * p                          # slow push in
    a = {"wide": -.3, "mid": .18, "close": -.12}[shot["cam"]] + .06 * p
    cam = (math.sin(a) * dist, ey, math.cos(a) * dist, 0, ty, 0, math.radians(50), *top, *low, sun, fog, amb)
    data = struct.pack("i16f", len(boxes), *cam)
    return data + b"".join(struct.pack("12f", *b) for b in boxes)


async def main():
    if not os.path.exists("./render"):
        subprocess.run("gcc -O3 -march=native -ffast-math -fopenmp render.c -o render -lm", shell=True, check=True)
    shots = parse("script.txt")
    os.makedirs("build", exist_ok=True)
    timed, pcm = [], b""
    for i, (shot, text) in enumerate(shots):
        path = f"build/{i}.wav"
        marks = await speak(text, path)
        with wave.open(path) as f:
            audio = f.readframes(f.getnframes())
        frames = math.ceil(len(audio) / 2 / 24000 * FPS)
        audio += b"\0" * (frames * 24000 * 2 // FPS - len(audio))   # keep sound and picture in step
        pcm += audio
        timed.append((shot, marks, frames))
    with wave.open("build/voice.wav", "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(24000); f.writeframes(pcm)

    rw, rh = 540, 960
    ray = subprocess.Popen(["./render", str(rw), str(rh)], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    out = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", "build/voice.wav",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-shortest", "video.mp4"], stdin=subprocess.PIPE)
    done, total = 0, sum(f for *_, f in timed)
    for shot, marks, frames in timed:
        for k in range(frames):
            now = k / FPS
            talking = any(a <= now <= b for a, b, _ in marks)
            ray.stdin.write(frame_data(shot, done / FPS, k / frames, talking))
            ray.stdin.flush()
            img = Image.frombytes("RGB", (rw, rh), ray.stdout.read(rw * rh * 3)).resize((W, H), Image.LANCZOS)
            said = [w for a, _, w in marks if a <= now]
            if said:
                caption(img, said[-1])
            out.stdin.write(img.tobytes())
            done += 1
        print(f"{done}/{total} frames", flush=True)
    ray.stdin.close(); out.stdin.close()
    ray.wait()
    if out.wait():
        sys.exit("ffmpeg failed")


asyncio.run(main())
