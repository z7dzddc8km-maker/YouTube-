"""Frames + voices + original music and sound effects -> chloe/Chloe and the Rainbow Unicorn.mp4"""
import glob, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from timeline import LINES, SCENES, LENGTH, SPEED, FPS, HERE

W, H, SR = 1080, 1920, 48000
ROOT = os.path.dirname(HERE)
FONT = ImageFont.truetype(os.path.join(ROOT, "fonts", "Poppins-Bold.ttf"), 112)
COL = {"N": (255, 226, 60), "C": (255, 130, 195), "U": (205, 170, 255)}
OUT = os.path.join(HERE, "Chloe and the Rainbow Unicorn.mp4")

def at(scene, frac=0.0):
    for n, s, d in SCENES:
        if n == scene:
            return s + d * frac

def captions():
    words = [(l["start"] + a, l["start"] + b, w, l["who"]) for l in LINES for a, b, w in l["marks"]]
    out = []
    for i, (a, b, w, who) in enumerate(words):
        nxt = words[i + 1][0] if i + 1 < len(words) else b + .6
        out.append((a, min(nxt, b + .5), w.strip('.,!?;:"'), who))
    return out

def draw_word(img, word, who, age):
    k = 1 + .22 * max(0, 1 - age / .12)
    box = FONT.getbbox(word, stroke_width=11)
    tile = Image.new("RGBA", (box[2] - box[0] + 30, box[3] - box[1] + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    d.text((15 - box[0], 28 - box[1]), word, font=FONT, fill=(0, 0, 0, 110), stroke_width=11, stroke_fill=(0, 0, 0, 110))
    d.text((15 - box[0], 18 - box[1]), word, font=FONT, fill=COL[who] + (255,), stroke_width=11, stroke_fill=(35, 16, 55, 255))
    k *= min(1, 1000 / tile.width)
    tile = tile.resize((int(tile.width * k), int(tile.height * k)), Image.LANCZOS)
    img.paste(tile, ((W - tile.width) // 2, int(H * .76) - tile.height // 2), tile)

# ---------------------------------------------------------------- sound
def t_(d): return np.arange(int(d * SR)) / SR

def mix():
    n = int(LENGTH * SR)
    voice, music, fx = (np.zeros(n, np.float32) for _ in range(3))
    def add(buf, t, sig, vol=1.0):
        i = int(t * SR)
        if 0 <= i < n:
            sig = sig[:n - i]; buf[i:i + len(sig)] += (sig * vol).astype(np.float32)
    for i, l in enumerate(LINES):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(HERE, "voice", f"{i:02d}.mp3"), "-af", f"atempo={SPEED}",
                              "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
        a = np.frombuffer(raw, np.float32)[:int((l["marks"][-1][1] + .25) * SR)].copy()
        a *= .11 / (np.sqrt(np.mean(a[np.abs(a) > .02] ** 2)) + 1e-6)         # even loudness between voices
        add(voice, l["start"], a)
    rng = np.random.default_rng(4)
    def bell(f, d=1.2):
        x = t_(d); return (np.sin(2 * np.pi * f * x) + .35 * np.sin(2 * np.pi * 2.76 * f * x) * np.exp(-6 * x)) * np.exp(-4 * x) * np.minimum(1, x * 400)
    def pluck(f, d=.5):
        x = t_(d); return (np.sin(2 * np.pi * f * x) + .4 * np.sin(4 * np.pi * f * x) + .15 * np.sin(6 * np.pi * f * x)) * np.exp(-7 * x) * np.minimum(1, x * 300)
    def pad(freqs, d):
        x = t_(d); env = np.minimum(1, x / .6) * np.minimum(1, (d - x) / .8)
        return sum(np.sin(2 * np.pi * f * x) + .2 * np.sin(2 * np.pi * f * 2.003 * x) for f in freqs) * env / len(freqs)
    note = lambda semis: 261.63 * 2 ** (semis / 12)
    # original tune: warm chords, plucked bounce and a music-box melody at 100 bpm
    beat, bar = .6, 2.4
    chords = [(0, 4, 7), (-5, -1, 2), (-3, 0, 4), (-7, -3, 0)]            # C G Am F
    tunes = [[16, None, 19, 16, 14, None, 12, None], [14, None, 11, 14, 19, None, 14, None],
             [16, None, 21, 19, 16, None, 12, 14], [17, None, 16, 14, 12, None, 9, None]]
    sad0, sad1 = at("sad"), at("believe")
    leap0 = at("leap", .48)
    t, k = 0.0, 0
    while t < LENGTH - .5:
        c = chords[k % 4]
        sad = sad0 - 1 <= t < sad1 - .5
        notes = [note(s - (1 if sad and i == 1 and c[1] - c[0] == 4 else 0) - 12) for i, s in enumerate(c)]
        add(music, t, pad(notes, bar + .6), .11)
        for j in range(8):
            when = t + j * beat / 2
            if not sad:
                add(music, when, pluck(note(c[(0, 1, 2, 1)[j % 4]])), .07)
                if j % 4 == 0: add(music, when, pluck(note(c[0] - 24), .9), .22)
                if j % 4 == 2: add(music, when, rng.standard_normal(int(.06 * SR)) * np.exp(-60 * t_(.06)), .025)
            m = tunes[k % 4][j]
            if m is not None and (not sad or j % 4 == 0):
                add(music, when, bell(note(m), 1.4), .085 if t < leap0 else .12)
        t += bar; k += 1
    # effects
    def sparkle(t, count=8, vol=.07, base=84):
        for i in range(count):
            add(fx, t + i * .07, bell(note(base - 60 + (0, 4, 7, 12, 16, 19, 24, 28)[i % 8] + 12), .7), vol)
    def clop(t, vol=.3):
        x = t_(.09); add(fx, t, np.sin(2 * np.pi * (520 * x - 1600 * x * x)) * np.exp(-55 * x), vol)
    def slurp(t):
        x = t_(.75); wob = np.sin(2 * np.pi * (170 * x + 260 * x * x) + 4 * np.sin(2 * np.pi * 17 * x))
        add(fx, t, (wob * .7 + rng.standard_normal(len(x)) * .18) * np.sin(np.pi * x / .75) ** 2, .22)
    def whoosh(t, d, vol):
        x = t_(d); s = np.cumsum(rng.standard_normal(len(x))); s -= np.convolve(s, np.ones(200) / 200, "same")
        add(fx, t, s / (np.abs(s).max() + 1e-6) * np.sin(np.pi * x / d) ** 2, vol)
    sparkle(at("trail", .1)); sparkle(at("trail", .6), vol=.05)
    for i in range(12): clop(at("peek", .25) + i * .34 + (i % 2) * .06, .12 + .015 * i)
    for i in range(8): clop(at("arrive", .05) + i * .42, .26)
    sparkle(at("arrive"), 16, .06)
    slurp(at("lick", .18)); slurp(at("lick", .45)); slurp(at("home", .46))
    for i in range(3): clop(at("mount", .75) + i * .25)
    x = t_(.5); add(fx, at("mount", .2), np.sin(2 * np.pi * (260 * x + 700 * x * x)) * np.sin(np.pi * x / .5), .16)
    whoosh(at("float", .02), 2.5, .2); whoosh(at("leap", .18), 2.6, .3); whoosh(at("home", .72), 1.2, .2)
    sparkle(at("float", .5))
    sparkle(leap0, 24, .1); add(fx, leap0, pad([note(s) for s in (0, 4, 7, 12)], 3.5), .2)
    sparkle(at("cheer"), 10); sparkle(at("end", .55), 8, .06)
    win = 4800
    c = np.cumsum(np.insert(np.abs(voice).astype(np.float64), 0, 0))
    env = (c[np.minimum(np.arange(n) + win // 2, n)] - c[np.maximum(np.arange(n) - win // 2, 0)]) / win
    duck = 1 - .55 * np.clip(env / .04, 0, 1)
    out = voice * 1.25 + music * duck * .9 + fx * (.6 + .4 * duck)
    out = np.tanh(out * 1.1)
    out[-int(1.2 * SR):] *= np.linspace(1, 0, int(1.2 * SR))
    path = os.path.join(HERE, "mix.wav")
    with wave.open(path, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((out * 30000).astype(np.int16).tobytes())
    return path

def main(folder):
    wav = mix()
    frames = sorted(glob.glob(os.path.join(folder, "f*.jpg")))
    want = int(round(LENGTH * FPS))
    if len(frames) != want:
        sys.exit(f"expected {want} frames, found {len(frames)}")
    caps = captions()
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-i", wav, "-af", "loudnorm=I=-15:TP=-1.5:LRA=9", "-ar", "48000",
                            "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-maxrate", "8M", "-bufsize", "16M",
                            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", OUT],
                           stdin=subprocess.PIPE)
    for k, p in enumerate(frames):
        img = Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS)
        now = k / FPS
        for a, b, w, who in caps:
            if a <= now < b:
                draw_word(img, w, who, now - a)
                break
        enc.stdin.write(img.tobytes())
    enc.stdin.close()
    if enc.wait():
        sys.exit("encode failed")

if __name__ == "__main__":
    main(sys.argv[1])
