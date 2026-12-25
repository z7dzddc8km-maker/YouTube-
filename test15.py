"""15-second style test (see research/animation-reference.md). python3 test15.py [--test] [stills]"""
import math, subprocess, sys, wave
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import film as f
import detail
from film import W, H, FPS, SR
S = math.sin

f.mv["VOICE"] = "en-US-AndrewMultilingualNeural"
f.mv["ENERGY"] = (15, 4, 10)
f.tiger = detail.tiger                         # richer animal, used by every shot
f.life = lambda o, t, outdoors: None          # detail.py places its own, clear of the characters

def dress(fn, deco, shake_at=None, zoom=None):
    def g(o, t, lt, p, talk):
        base, eye, tgt = fn(o, t, lt, p, talk)
        deco(o, t)
        if zoom: eye, tgt = zoom(p)
        if shake_at is not None and 0 <= lt - shake_at < .45:
            k = .14 * (1 - (lt - shake_at) / .45)
            eye = (eye[0] + k * S(lt * 70), eye[1] + k * S(lt * 53), eye[2])
        return base, eye, tgt
    return g

def phone_low(o, t, lt, p, talk):
    f.man(o, dict(f.GUY, swing=(1.5, -.3)), 0, 0, t, lt, 0, "talk", "happy", False)
    f.phone(o, .7, 1.82, 1.0, t, .8)
    return f.world.bedroom(), (f.lerp(-.9, .9, p), 2.5, 6.0), (.1, 1.9, 0)

def uhoh(o, t, lt, p, talk):
    f.man(o, f.GRUG, 0, 0, t, lt, .25 * S(lt * 9), "talk", "scared", False)
    return f.night(), (f.lerp(.5, 0, p), 2.4, f.lerp(5.4, 4.0, p)), (0, 2.3, 0)

def chase(o, t, lt, p, talk):
    x = f.lerp(1.0, -3.0, p)
    f.man(o, f.GRUG, x, .4, t, lt, -math.pi / 2, "run", "scared", False)
    f.tiger(o, x + 3.0, .4, t, -math.pi / 2)
    return f.night(), (x + 1.5, 2.8, 12.5), (x + 1.5, 1.4, 0)

def tree_night(o, t, lt, p, talk):
    _, eye, tgt = f.up_tree(o, t, lt, p, talk)
    return f.night(), eye, tgt

wake = dress(f.wake_shot, detail.night, .7)
phone = dress(phone_low, detail.bedroom)
meet = dress(f.meet, detail.meadow)
rustle = dress(f.rustle, detail.night, 1.4)
face = dress(uhoh, detail.night)
eyes = dress(f.tiger_close, detail.night, .5, lambda p: ((.7, 1.75, 5.4), (0, 1.35, f.lerp(-1.6, .4, p))))
run = dress(chase, detail.night, 0)
tree = dress(tree_night, detail.night)
f.WIDE = (eyes, run, tree)
f.SHOTS[:] = [
    (wake, "Two a.m. Ping! Your eyes pop open."),
    (phone, "And your phone's already in your hand. Why?"),
    (meet, "Say hello to Grug!"),
    (rustle, "One night, Grug hears... crack!"),
    (face, "Uh oh."),
    (eyes, "Two yellow eyes!"),
    (run, "Run, Grug, run!"),
    (tree, "Straight up a tree!"),
]
NIGHT = (wake, rustle, face, eyes, run, tree)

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
    ray.stdin.write(f.frame_bytes(i, k, frames, [], t0)); ray.stdin.flush()   # narrator: mouths stay shut
    img = f.glow(np.frombuffer(ray.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3))
    said = [(a, w) for a, _, w in marks if a <= k / FPS]
    if said: caption(img, said[-1][1], k / FPS - said[-1][0])
    return img

def mix(data):
    voice = np.concatenate([d[2] for d in data]); voice *= .8 / max(np.percentile(np.abs(voice), 99.7), .01)
    n = len(voice); fx = np.zeros(n, np.float32); g = np.random.default_rng(1)
    starts = np.cumsum([0] + [d[0] / FPS for d in data]); at = {s[0]: starts[i] for i, s in enumerate(f.SHOTS)}
    x = lambda d: np.arange(int(d * SR)) / SR
    def add(t, s, v):
        i = int(t * SR); s = s[:max(0, n - i)]; fx[i:i+len(s)] += s * v
    def noise(d, smooth=1): return np.convolve(g.standard_normal(len(x(d))), np.ones(smooth) / smooth, "same")
    def boom(t, v=.7): a = x(.8); add(t, np.sin(2*np.pi*(48*a + 2*(1-np.exp(-a*25)))) * np.exp(-a*5), v)
    for i, (fn, _) in enumerate(f.SHOTS):
        t, d = starts[i], data[i][0] / FPS
        if fn in NIGHT:                                      # crickets and fire crackle
            for c in np.arange(0, d, .42):
                for j in range(3): a = x(.035); add(t + c + j*.05, np.sin(2*np.pi*4300*a) * np.sin(np.pi*a/.035), .035)
            for _ in range(int(d * 9)): a = x(.012); add(t + g.uniform(0, d), noise(.012) * np.exp(-a*350), g.uniform(.04, .14))
        if i:
            a = x(.24); add(t - .12, noise(.24, 10) * np.sin(np.pi*a/.24) ** 2, .45)
    a = x(.6); add(at[wake] + .7, (np.sin(2*np.pi*1320*a) + .6*np.sin(2*np.pi*1760*a)) * np.exp(-a*8), .25); boom(at[wake] + .7, .4)
    a = x(.5); [add(at[phone] + .5 + k, np.sin(2*np.pi*170*a) * (np.sin(a*90) > 0) * np.exp(-a*3), .18) for k in (0, .7)]
    for k, hz in enumerate((523, 659, 784, 1047)): a = x(.5); add(at[meet] + k*.08, np.sin(2*np.pi*hz*a) * np.exp(-a*7), .2)
    for k in range(3): a = x(.09); add(at[rustle] + 1.4 + k*.04, noise(.09) * np.exp(-a*55), .5)
    for k in range(2): a = x(.45); add(at[face] + .1 + k*.5, np.sin(2*np.pi*55*a) * np.exp(-a*12), .8)   # heartbeat
    a = x(1.2); add(at[eyes] + .4, (np.sin(2*np.pi*80*a + 4*np.sin(2*np.pi*27*a)) + .25*noise(1.2, 8)) * np.sin(np.pi*a/1.2), .55)
    boom(at[eyes] + .4)
    for k in np.arange(0, data[6][0] / FPS, .17): boom(at[run] + k, .3)                                    # feet
    boom(at[tree], .6)
    m = np.tanh((voice + fx * .7) * 1.05)
    with wave.open("build/mix.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 30000).astype(np.int16).tobytes())

subprocess.run("gcc -O3 -march=native -ffast-math -fopenmp render.c -o render -lm", shell=True, check=True)
data = f.voices()
starts = np.cumsum([0] + [d[0] for d in data])
print("seconds", starts[-1] / FPS, flush=True)
ray = f.tracer()
if "stills" in sys.argv:
    sh = [cv2.resize(frame(ray, i, int(n*p), n, mk, starts[i]/FPS), (270, 480)) for i, (n, mk, _) in enumerate(data) for p in (.35, .85)]
    cv2.imwrite("sheet.jpg", cv2.cvtColor(np.vstack([np.hstack(sh[i:i+4]) for i in range(0, 16, 4)]), cv2.COLOR_RGB2BGR))
    mix(data)
else:
    mix(data)
    out = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
        "-i", "-", "-i", "build/mix.wav", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
        "-af", "loudnorm=I=-14:TP=-1.5", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", "test15.mp4"], stdin=subprocess.PIPE)
    for i, (n, mk, _) in enumerate(data):
        for k in range(n): out.stdin.write(frame(ray, i, k, n, mk, starts[i]/FPS).tobytes())
        print("shot", i, flush=True)
    out.stdin.close(); sys.exit(out.wait())
