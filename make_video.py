"""Turns a story (STORY box or script.txt) into a vertical 3D video."""
import asyncio, math, os, re, struct, subprocess, sys, wave
import cv2
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import world

W, H, FPS = int(os.getenv("WIDTH", 1080)), int(os.getenv("HEIGHT", 1920)), 24
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "Poppins-Bold.ttf")
VOICE = os.getenv("VOICE") or (open("voice.txt").read().strip() if os.path.exists("voice.txt") else "en-US-AndrewNeural")
# how lively the narrator is: (speed %, pitch Hz, how much it changes between lines)
ENERGY = {"calm": (8, 0, 3), "lively": (18, 10, 8), "hype": (27, 18, 13)}[os.getenv("ENERGY") or "lively"]
TEST = "--test" in sys.argv          # silent audio, no internet needed

# words that choose a set or an action when a line has no tags
SET_WORDS = {"bedroom": r"\b(bed|bedroom|room|home|house|window|sleep|woke|mom|dad)\b",
             "forest": r"\b(forest|woods|tree|trees|jungle)\b",
             "doors": r"\b(door|doors|castle|choose|portal)\b",
             "night": r"\b(night|dark|midnight|moon)\b",
             "street": r"\b(town|street|school|morning|outside|city|day)\b"}
ACTION_WORDS = {"run": r"\b(ran|run|running|chase[ds]?|escaped?)\b", "walk": r"\b(walk\w*|went|follow\w*)\b",
                "wave": r"\b(hi|hello|bye|wave[ds]?|welcome)\b", "point": r"\b(there|look|that|point\w*)\b",
                "think": r"\b(think|thought|wonder\w*|maybe|why|remember\w*)\b",
                "jump": r"\b(suddenly|scream\w*|jump\w*|boom|bang|but then)\b"}
SCARY = r"\b(scared|afraid|scream\w*|ran|footsteps|knock\w*|monster|creature|dark|behind|waiting|gone|never)\b"


def read_story():
    text = os.getenv("STORY", "").strip()
    if not text:
        text = open("script.txt", encoding="utf-8").read()
    lines = [l.strip() for l in text.splitlines() if l.strip() and not l.strip().startswith("#")]
    if len(lines) == 1:              # a single paragraph: one shot per sentence
        lines = [s for s in re.split(r"(?<=[.!?])\s+(?=[\[A-Z\"'])", lines[0]) if s]
    return lines[:60]


def parse(lines):
    shots, place = [], "street"
    for line in lines:
        m = re.match(r"\[(.*?)\]\s*(.*)", line)
        words = m.group(2) if m else line
        tags = m.group(1).lower().split() if m else []
        low = words.lower()
        if not words:
            continue
        found = next((t for t in tags if t in world.SETS), None) or next((s for s, r in SET_WORDS.items() if re.search(r, low)), None)
        place = found or place
        mood = next((t for t in tags if t in ("happy", "scared", "angry")), None) or ("scared" if re.search(SCARY, low) else "happy")
        action = next((t for t in tags if t in ("talk", "walk", "run", "wave", "point", "think", "jump")), None) \
            or next((a for a, r in ACTION_WORDS.items() if re.search(r, low)), "talk")
        cam = next((t for t in tags if t in ("wide", "mid", "close")), None) or ("wide" if not shots else ("mid", "close", "wide")[len(shots) % 3])
        monster = "monster" in tags or bool(re.search(r"\b(monster|creature|there it was)\b", low))
        shots.append((dict(set=place, mood=mood, action=action, cam=cam, monster=monster, no=len(shots)), words))
    if not shots:
        sys.exit("The story is empty")
    return shots


async def speak(text, path, shot):
    """Returns [(start, end, word)] and writes the voice to path."""
    words = text.split()
    if TEST:
        n = int(24000 * .3 * len(words))
        with wave.open(path, "wb") as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(24000); f.writeframes(b"\0\0" * n)
        return [(i * .3, (i + 1) * .3, w) for i, w in enumerate(words)]
    import edge_tts
    rate, pitch, swing = ENERGY
    pitch += (0, 1, -1)[shot["no"] % 3] * swing // 2
    if text.rstrip().endswith("!"):
        rate, pitch = rate + swing, pitch + swing
    elif text.rstrip().endswith("?"):
        pitch += swing
    elif shot["mood"] == "scared":
        rate -= 4
    mp3 = path + ".mp3"
    for attempt in range(6):          # the free voice service sometimes drops a request
        marks = []
        try:
            with open(mp3, "wb") as f:
                async for c in edge_tts.Communicate(text, VOICE, rate=f"{rate:+d}%", pitch=f"{pitch:+d}Hz",
                                                    boundary="WordBoundary").stream():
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
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", mp3, "-ar", "24000", "-ac", "1", path], check=True)
    if not marks:
        sys.exit("the voice service sent no word timings")
    return marks


def frame_data(shot, t, lt, dur, talking):
    boxes, top, low, sun, fog, amb = world.SETS[shot["set"]]()
    mood, action, no = shot["mood"], shot["action"], shot["no"]
    p = lt / max(dur, .1)
    hx, hz, yaw = 0.0, 0.0, .1 * math.sin(t * .8)
    if action in ("walk", "run"):
        hz = -.6 + (1.5 if action == "run" else .9) * p
    if shot["set"] == "doors" and shot["cam"] != "close":
        hx, hz, yaw = (-1.35 if shot["cam"] == "wide" else -.7), hz + .3, .2   # stand beside the doors
    world.person(boxes, hx, hz, yaw, t, mood, world.CAVEMAN, action, talking, lt)
    if shot["set"] in ("street", "night") and not shot["monster"] and shot["cam"] != "close":
        world.person(boxes, -1.75, -1.1, .5, t, "happy", world.FRIEND, "wave" if no == 0 else "talk", False, lt, seed=5)
    if shot["monster"]:
        world.creature(boxes, 1.15, -2.7, t, lt)

    dist, ey, ty = {"wide": (9.0, 3.1, 1.6), "mid": (6.0, 2.2, 1.6), "close": (3.8, 2.25, 2.0)}[shot["cam"]]
    if shot["monster"]:
        dist, ey, ty = max(dist, 8.0), 1.5, 2.5
    if shot["set"] == "doors" and shot["cam"] == "wide":
        dist, ey, ty = 10.5, 2.0, 2.3
    ease = 1 - (1 - min(lt / .35, 1)) ** 3
    dist *= 1.14 - .14 * ease - .08 * p        # snap in on each cut, then push
    a = (-.28, .2, -.1, .3)[no % 4] * (.6 if shot["cam"] == "close" else 1) + .09 * p * (1 if no % 2 else -1)
    sx = sy = 0.0
    if mood == "scared":
        k = .012 + (.07 * max(0, 1 - lt / .4) if action == "jump" else 0)
        sx, sy = k * math.sin(t * 31), k * math.sin(t * 43)
    cam = (math.sin(a) * dist + sx, ey + sy, math.cos(a) * dist + hz * .4, sx, ty + sy, hz * .4,
           math.radians(50), *top, *low, sun, fog, amb)
    data = struct.pack("i16f", len(boxes), *cam)
    return data + np.asarray(boxes, np.float32).tobytes()


def glow(frame):
    """Bright things bleed light, like the game renders."""
    small = cv2.resize(frame, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    lum = small.max(axis=2).astype(np.int16)
    small = (small * (np.clip((lum - 205) / 45, 0, 1)[..., None])).astype(np.uint8)
    bloom = cv2.addWeighted(cv2.GaussianBlur(small, (0, 0), W / 200), .55, cv2.GaussianBlur(small, (0, 0), W / 55), .55, 0)
    return cv2.add(frame, cv2.resize(bloom, (W, H), interpolation=cv2.INTER_LINEAR))


_words = {}
CAPTION_Y = .66


def caption(frame, word, age):
    word = word.strip('.,!?;:"').lower() or word
    scale = .72 + .28 * min(age / .09, 1) + .06 * math.sin(min(age / .18, 1) * math.pi)
    if word not in _words:
        size = int(W * .12)
        font = ImageFont.truetype(FONT, size)
        while font.getlength(word) > W * .86 and size > 30:
            size -= 6
            font = ImageFont.truetype(FONT, size)
        edge = size // 8
        l, t, r, b = font.getbbox(word, stroke_width=edge)
        im = Image.new("RGBA", (r - l + 20, b - t + 30))
        d = ImageDraw.Draw(im)
        d.text((10 - l, 20 - t), word, font=font, fill=(0, 0, 0, 150), stroke_width=edge, stroke_fill=(0, 0, 0, 150))
        d.text((10 - l, 10 - t), word, font=font, fill=(255, 255, 255, 255), stroke_width=edge, stroke_fill=(0, 0, 0, 255))
        _words[word] = np.array(im)
    im = _words[word]
    im = cv2.resize(im, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    h, w = im.shape[:2]
    w, h = min(w, W), min(h, H // 4)
    im = im[:h, :w]
    x, y = (W - w) // 2, int(H * CAPTION_Y) - h // 2
    a = im[..., 3:4].astype(np.uint16)
    frame[y:y + h, x:x + w] = ((im[..., :3] * a + frame[y:y + h, x:x + w] * (255 - a)) // 255).astype(np.uint8)


async def main():
    subprocess.run("gcc -O3 -march=native -ffast-math -fopenmp render.c -o render -lm", shell=True, check=True)
    shots = parse(read_story())
    os.makedirs("build", exist_ok=True)
    timed, pcm = [], []
    for shot, text in shots:
        path = f"build/{shot['no']}.wav"
        marks = await speak(text, path, shot)
        with wave.open(path) as f:
            audio = f.readframes(f.getnframes())
        end = marks[-1][1] + .18                 # cut the dead air after each line
        frames = math.ceil(end * FPS)
        need = frames * 24000 // FPS * 2
        pcm.append(audio[:need] + b"\0" * max(0, need - len(audio)))
        timed.append((shot, marks, frames))
    with wave.open("build/voice.wav", "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(24000); f.writeframes(b"".join(pcm))

    ray = subprocess.Popen(["./render", str(W), str(H)], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    sound = "highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,equalizer=f=3200:t=q:w=1:g=3,loudnorm=I=-14:TP=-1.5"
    out = subprocess.Popen([FFMPEG, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", "build/voice.wav",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                            "-af", sound, "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest",
                            "-movflags", "+faststart", "video.mp4"], stdin=subprocess.PIPE)
    done, total = 0, sum(f for *_, f in timed)
    for shot, marks, frames in timed:
        for k in range(frames):
            now = k / FPS
            talking = any(a - .05 <= now <= b + .05 for a, b, _ in marks)
            ray.stdin.write(frame_data(shot, done / FPS, now, frames / FPS, talking))
            ray.stdin.flush()
            img = np.frombuffer(ray.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3)
            img = glow(img)
            said = [(a, w) for a, _, w in marks if a <= now]
            if said:
                caption(img, said[-1][1], now - said[-1][0])
            out.stdin.write(img.tobytes())
            done += 1
            if done % 48 == 0 or done == total:
                print(f"{done}/{total} frames", flush=True)
    ray.stdin.close(); out.stdin.close()
    ray.wait()
    if out.wait():
        sys.exit("ffmpeg failed")


asyncio.run(main())
