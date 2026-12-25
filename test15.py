"""15-second style test (see research/animation-reference.md). python3 test15.py [--test] [stills]"""
import math, subprocess, sys, wave, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import film as f
from film import W, H, FPS, SR

f.mv["VOICE"] = "en-US-AndrewMultilingualNeural"
f.mv["ENERGY"] = (12, 3, 8)
def phone_low(o, t, lt, p, talk):          # phone at chest height, face clear
    f.man(o, dict(f.GUY, swing=(1.5, -.3)), 0, 0, t, lt, 0, "talk", "happy", False)
    f.phone(o, .7, 1.82, 1.0, t, .8)          # in his hand, face clear
    return f.world.bedroom(), (f.lerp(-.9, .9, p), 2.5, 6.0), (.1, 1.9, 0)

def tree_night(o, t, lt, p, talk):           # same night as the tiger shot
    _, eye, tgt = f.up_tree(o, t, lt, p, talk)
    return f.night(), eye, tgt

f.WIDE = f.WIDE + (tree_night,)
f.SHOTS[:] = [
    (f.wake_shot, "Two a.m. Ping! Your eyes pop open."),
    (phone_low, "And your phone's already in your hand. Why?"),
    (f.meet, "Say hello to Grug."),
    (f.rustle, "One night, Grug hears... crack!"),
    (f.tiger_close, "Two yellow eyes."),
    (tree_night, "And Grug is gone. Straight up a tree!"),
]
_c = {}
def caption(img, word, age):
    word = word.strip('.,!?;:"').lower() or word
    if word not in _c:
        font = ImageFont.truetype(f.mv["FONT"], 124)
        l, t, r, b = font.getbbox(word, stroke_width=16)
        im = Image.new("RGBA", (r - l + 20, b - t + 30)); d = ImageDraw.Draw(im)
        d.text((10 - l, 20 - t), word, font=font, fill=(20, 16, 8, 255), stroke_width=16, stroke_fill=(20, 16, 8, 255))
        d.text((10 - l, 10 - t), word, font=font, fill=(255, 232, 40, 255), stroke_width=14, stroke_fill=(20, 16, 8, 255))
        _c[word] = np.array(im)
    s = .7 + .3 * min(age / .08, 1) + .09 * math.sin(min(age / .17, 1) * math.pi)
    im = cv2.resize(_c[word], None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    h, w = im.shape[:2]; x, y = (W - w) // 2, int(H * .74) - h // 2
    a = im[..., 3:4].astype(np.uint16)
    img[y:y+h, x:x+w] = ((im[..., :3] * a + img[y:y+h, x:x+w] * (255 - a)) // 255).astype(np.uint8)

def frame(ray, i, k, frames, marks, t0):
    # no marks passed to the scene: mouths stay shut for the narrator (BRAND.md)
    ray.stdin.write(f.frame_bytes(i, k, frames, [], t0)); ray.stdin.flush()
    img = f.glow(np.frombuffer(ray.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3))
    said = [(a, w) for a, _, w in marks if a <= k / FPS]
    if said: caption(img, said[-1][1], k / FPS - said[-1][0])
    return img

def mix(data):
    m = np.concatenate([d[2] for d in data]); m *= .8 / max(np.percentile(np.abs(m), 99.7), .01)
    starts = np.cumsum([0] + [d[0] / FPS for d in data]); g = np.random.default_rng(1)
    x = lambda d: np.arange(int(d * SR)) / SR
    def add(t, s, v):
        i = int(t * SR); s = s[:max(0, len(m) - i)]; m[i:i+len(s)] += s * v
    for s in starts[1:-1]:                                   # soft whoosh into each scene
        a = x(.22); n = np.convolve(g.standard_normal(len(a)), np.ones(12) / 12, "same")
        add(s - .11, n * np.sin(np.pi * a / .22) ** 2, .25)
    a = x(.5); add(starts[0] + .7, np.sin(2*np.pi*1320*a) * np.exp(-a*9), .3)
    for i in range(3): a = x(.08); add(starts[3] + 1.3 + i*.05, g.standard_normal(len(a)) * np.exp(-a*60), .4)
    a = x(1.2); add(starts[4] + .1, np.sin(2*np.pi*75*a + 3*np.sin(2*np.pi*28*a)) * np.sin(np.pi*a/1.2), .35)
    m = np.tanh(m * 1.05)
    with wave.open("build/mix.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 30000).astype(np.int16).tobytes())

subprocess.run("gcc -O3 -march=native -ffast-math -fopenmp render.c -o render -lm", shell=True, check=True)
data = f.voices()
starts = np.cumsum([0] + [d[0] for d in data])
print("seconds", starts[-1] / FPS, flush=True)
ray = f.tracer()
if "stills" in sys.argv:
    sh = [cv2.resize(frame(ray, i, int(n*p), n, mk, starts[i]/FPS), (270, 480)) for i, (n, mk, _) in enumerate(data) for p in (.3, .8)]
    cv2.imwrite("sheet.jpg", cv2.cvtColor(np.vstack([np.hstack(sh[i:i+4]) for i in range(0, 12, 4)]), cv2.COLOR_RGB2BGR))
else:
    mix(data)
    out = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
        "-i", "-", "-i", "build/mix.wav", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
        "-af", "loudnorm=I=-15:TP=-1.5", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", "test15.mp4"], stdin=subprocess.PIPE)
    for i, (n, mk, _) in enumerate(data):
        for k in range(n): out.stdin.write(frame(ray, i, k, n, mk, starts[i]/FPS).tobytes())
        print("shot", i, flush=True)
    out.stdin.close(); sys.exit(out.wait())
