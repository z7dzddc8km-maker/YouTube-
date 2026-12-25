"""Story timing shared by the picture (film.py) and the sound (assemble.py)."""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
FPS, TOTAL = 24, 85.0
S, C, PI = math.sin, math.cos, math.pi
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k

SCRIPT = json.load(open(os.path.join(HERE, "script.json")))
try:
    WORDS = json.load(open(os.path.join(HERE, "voice", "words.json")))
except FileNotFoundError:
    WORDS = [[[i * .36, i * .36 + .3, w] for i, w in enumerate(t.split())] for _, _, t in SCRIPT]
SPEED = max(1.0, sum(m[-1][1] for m in WORDS) / 73.0)          # tighten the read so the film fits
WORDS = [[[a / SPEED, b / SPEED, w] for a, b, w in m] for m in WORDS]
def timeline():
    """Each line starts after a short pause; spare time becomes breathing room for the action."""
    durs = [m[-1][1] + .15 for m in WORDS]
    extra = {"trail": .5, "peek": 1.2, "arrive": 1.6, "lick": 1.2, "mount": 1.8, "float": 2.2, "leap": 3.0,
             "cheer": 1.5, "home": 1.2, "end": .8}
    pads = []
    for i, (scene, _, _) in enumerate(SCRIPT):
        last = i + 1 == len(SCRIPT) or SCRIPT[i + 1][0] != scene
        pads.append(.2 + (extra.get(scene, .3) if last else 0))
    spare = TOTAL - sum(durs) - sum(pads)
    pads = [p * (TOTAL - sum(durs)) / sum(pads) for p in pads]
    lines, scenes, t = [], [], 0.0
    for i, (scene, who, text) in enumerate(SCRIPT):
        lines.append(dict(start=t + .2, who=who, marks=WORDS[i], scene=scene))
        d = durs[i] + pads[i]
        if scenes and scenes[-1][0] == scene: scenes[-1][2] += d
        else: scenes.append([scene, t, d])
        t += d
    return lines, scenes, t
LINES, SCENES, LENGTH = timeline()

def speaking(t, who):
    for l in LINES:
        if l["who"] == who:
            for a, b, w in l["marks"]:
                if l["start"] + a <= t <= l["start"] + b:
                    return .25 + .75 * abs(S((t - l["start"] - a) / max(b - a, .05) * PI * max(1, len(w) // 3)))
    return 0.0

