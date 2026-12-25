# Code and animation review for video 3 (gossip)

**Scope.** `film.py`, `newyear.py`, `world.py`, `render.c`, `make_video.py`. `gossip.py` appeared and changed during the review, so notes on it are as read at about 08:00 on 25 December; recheck before acting. Every fix below lives in the new film file and leaves the other files alone.

**How checked.** Sketches were run on copies in `/tmp`: single test frames and scene-data checks, no full render, silent test timing, nothing judged by ear or in motion. **[ran]** = the core was run. **[seen]** = visible in the `sheet.jpg` stills of 07:49, which predate later edits to `gossip.py`. **[code]** = from reading only. **[sketch]** = not run.

## Priority

| # | Change | Why it matters | Extra render cost |
|---|---|---|---|
| 1 | Stop "Pause." being spoken and captioned | Obvious mistake | 0.5 s pause = 12 frames |
| 2 | Real close-ups, cut on words | Every framing is wide | About +0.2 s per close-up frame |
| 3 | Fix washed-out sky and fire | Looks faded and fake | None |
| 4 | Pose characters: lean, hands, eyes, brows | Main source of stiffness | None measurable |
| 5 | Ground the walk, stop slides, sit properly | Floating and gliding | None |
| 6 | Smooth gesture snaps | Jerky between words | None |
| 7 | Spend spare time on gags | Slow | None |
| 8 | Contact shadows | Characters float at night and indoors | About +0.01 s |
| 9 | Clean up fireflies and sleeper pose | Read as glitches | None |

## 1. "Pause." is read aloud [code]

`bok_napping` has `Pause.` inside its line, so the voice says it and it appears as a caption. Delete the word and insert silence. [ran: helper]

```python
from film import FPS, SR
def said(marks, word, n=0):                      # start time of the n-th "word"
    hit = [a for a, _, w in marks if w.strip('.,!?"\'').lower() == word]
    return hit[n] if len(hit) > n else 1e9

def pause(seg, marks, at, sec):                  # returns audio, marks, extra frames
    frames = round(sec * FPS); sec = frames / FPS; i = int(at * SR)
    seg = np.concatenate([seg[:i], np.zeros(frames * SR // FPS, np.float32), seg[i:]])
    return seg, [(a + sec, b + sec, w) if a >= at - .01 else (a, b, w) for a, b, w in marks], frames

data = film.voices()
i = [f for f, _ in film.SHOTS].index(bok_napping)
n, marks, audio = data[i]
audio, marks, extra = pause(audio, marks, said(marks, "bok", 1), .5)
data[i] = (n + extra, marks, audio)
```

## 2. There are no close-ups [code]

Importing `newyear` sets `film.CUTS` to zooms of 1.08 to 1.28, and `gossip.py` keeps them with every shot in `WIDE`. The zoom multiplies camera distance, so almost every framing is farther than the scene asked for. The gasp "punch in" ends about 20% farther than written. [sketch]

```python
film.CUTS = ((1.0, 0, 0), (.8, .2, .2), (1.05, -.16, 0), (.72, -.2, .25))
film.WIDE = (big_pig, walk_in, bok_walks_in)     # only shots that need the width
base_cam, MARKS = film.camera, []                # MARKS is filled by the wrapper in point 6
CLOSE = {gasp: ("napping", (-.4, 2.45, .3), 3.0)}  # word, face position, distance

def camera(fn, eye, tgt, t, lt, dur):
    if fn in CLOSE:
        word, face, d = CLOSE[fn]
        a = lt - said(MARKS, word)
        if 0 <= a < 1.3:
            d *= 1 + .15 * math.exp(-12 * a) - .04 * a
            return (face[0], face[1] + .1, face[2] + d), face
    return base_cam(fn, eye, tgt, t, lt, dur)
film.camera = camera
```

Add cues for "don't" (the whisper), "pig" (the pig's snout), Grug's eyes on "needs" and Bok's face on "proud". At distance 3 a head fills about half the frame width.

For a lens zoom instead of a move, patch the packed field of view: `data[:28] + struct.pack("f", math.radians(30)) + data[32:]`. [ran]

## 3. Washed-out sky and fire [seen]

- `glow` blooms anything brighter than 205, which includes the whole day sky. The castle towers melt into it. A threshold of 240 on day shots restored a clean blue sky in a test frame. [ran]
- In `fireside`, the flames sit at `z=1.5`, between the camera and the actors, and bloom over their bodies. Move the fire to `z <= -.3` or to one side. [code]

```python
def glow2(frame, lo=240):
    small = cv2.resize(frame, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    lum = small.max(axis=2).astype(np.int16)
    small = (small * (np.clip((lum - lo) / (250 - lo), 0, 1)[..., None])).astype(np.uint8)
    bloom = cv2.addWeighted(cv2.GaussianBlur(small, (0, 0), W / 200), .55, cv2.GaussianBlur(small, (0, 0), W / 55), .55, 0)
    return cv2.add(frame, cv2.resize(bloom, (W, H), interpolation=cv2.INTER_LINEAR))

DAY, old_glow, CUR_FN = (meadow_shots + street_shots), film.glow, [None]   # your tuples of scene functions
film.glow = lambda im: (glow2 if CUR_FN[0] in DAY else old_glow)(im)       # set CUR_FN[0] in point 6
```

## 4. Posing without editing `world.py` [ran]

This is the biggest gain. `world.person` only has preset actions, but recording each joint as it is built gives handles on every body part afterwards. In test frames it produced a clear lean-in, a hand-to-mouth whisper and an open-mouthed gasp.

```python
_joint, LOG = world.Node.joint, []
def joint(self, pos, **turn):
    n = _joint(self, pos, **turn); LOG.append((len(self.out), n)); return n
world.Node.joint = joint

def rig(o, look, x, z, t, lt, **kw):             # needs bend=True
    n0, j0 = len(o), len(LOG)
    film.man(o, dict(look), x, z, t, lt, **kw)
    j = LOG[j0:]
    P = dict(zip("hipL kneeL hipR kneeR body shL elL shR elR head".split(), j))
    P["range"] = (n0, len(o))
    P["head_end"] = j[10][0] if len(j) > 10 else len(o)   # walkers: includes dust puffs
    return P

def turn(boxes, pivot, frame, **ang):
    R, p = frame @ world.rot(**ang) @ frame.T, np.array(pivot)
    for b in boxes:
        b[0:3] = p + R @ (np.array(b[0:3]) - p)
        b[6:15] = (R @ np.array(b[6:15]).reshape(3, 3)).flatten()

def lean(o, P, yaw, a):                          # everything above the legs
    i, body = P["body"]
    turn(o[i:P["range"][1]], body.pos, world.rot(yaw), pitch=a)

def off(o, P):                                   # what film.man added: breathing, y=
    i, body = P["body"]
    return np.array(o[i][0:3]) - (body.pos + body.m @ np.array((0, .48, 0)))

def set_arm(o, P, side, pitch, lift=.1, elbow=.3):   # before lean(); not the club hand
    k = "L" if side < 0 else "R"; (i, _), (j, _) = P["sh" + k], P["el" + k]
    sh = _joint(P["body"][1], (side * .58, .82, 0), pitch=-pitch, roll=side * lift)
    el = _joint(sh, (0, -.4, 0), pitch=-elbow)
    d = off(o, P)
    for b, node, y, z in ((o[i], sh, -.17, 0), (o[j], el, -.17, 0), (o[j + 1], el, -.44, .01)):
        b[0:3] = node.pos + node.m @ np.array((0, y, z)) + d; b[6:15] = node.m.flatten()
    return el

def gaze(o, P, x, y):                            # move pupils: look at the phone, pig, Bok
    hd = P["head"][1]
    for b in o[P["head"][0]:P["head_end"]]:
        if max(abs(b[3] - .06), abs(b[4] - .07)) < .012 or abs(b[3] - .0175) < .001:
            b[0:3] = np.array(b[0:3]) + hd.m @ np.array((x, y, 0))

def brows(o, P, lift):                           # surprise, suspicion
    hd = P["head"][1]
    for b in o[P["head"][0]:P["head_end"]]:
        if abs(b[3] - .11) < 1e-3 and abs(b[4] - .025) < 1e-3:
            b[0:3] = np.array(b[0:3]) + hd.m @ np.array((0, lift, .02))
```

Poses that rendered well:

```python
set_arm(o, B, -1, 1.15, -.45, 1.9); lean(o, B, -.5, .3); lean(o, A, .5, .2)   # whisper
for s in (-1, 1): set_arm(o, A, s, .9, -.1, 2.0)                             # gasp (noclub)
A["head"][1].ball((0, .16, .40), (.26, .32, .06), "3d0f12", glow=.9)          # O mouth; add off(o, A) if y != 0
```

Drive the pose amount from a word time with an overshoot, so it arrives on the beat:

```python
def back_out(x, k=1.7):
    x = min(max(x, 0), 1) - 1
    return 1 + x * x * ((k + 1) * x + k)
a = back_out((lt - said(MARKS, "leans")) / .25)
```

Use it in `lean` and `oona_leans`, which currently slide the whole body sideways instead of leaning. It also gets you head-turns and facepalms. Oona's hair is built apart from her head (`oona`), so it will not follow head movement; add it to `P["head"][1]` instead. [code]

## 5. Floating walk, slides, fake sitting

- **Walk.** `gait` drives the legs but the body bob still runs off the clock, and soles sit between -0.04 and +0.10 off the ground. Planting the lowest sole gave 0.000 over 96 frames. Walking only; a run should leave the ground. [ran]

```python
def plant(o, P):
    low = 9
    for k in ("kneeL", "kneeR"):
        b = o[P[k][0] + 1]; R = np.array(b[6:15]).reshape(3, 3)
        low = min(low, b[1] - float(np.abs(R[1]) @ np.array(b[3:6])))
    for b in o[P["range"][0]:P["range"][1]]: b[1] -= low
```

- **Slides.** `oona_leans`, `lean` and `needs` move `x` with no steps. Lean instead, or use `walk()` with the walk action. [code]
- **Sitting.** `y=-.2` just sinks the feet into the floor. This bends the legs properly: [ran]

```python
def sit(o, P, drop=.55):
    for s in "LR":
        i, hip = P["hip" + s]; k, _ = P["knee" + s]
        turn(o[i:k + 2], hip.pos, hip.m, pitch=-1.45)
        turn(o[k:k + 2], o[i][0:3] + (o[i][0:3] - hip.pos), hip.m, pitch=1.45)
    for b in o[P["range"][0]:P["range"][1]]: b[1] -= drop
```

## 6. Gestures snap between words [ran: wrapper]

The talk pose in `world.person` is on or off, so each pause flips the arms in one frame. The silent test has no gaps and hides this. Merge gaps under 0.35 s, but wrap `newyear._frame`: `newyear.frame_bytes` matches quote marks to words by position and must still receive the raw marks.

```python
def merge(marks, gap=.35):
    out = []
    for a, b, _ in marks:
        if out and a - out[-1][1] < gap: out[-1][1] = b
        else: out.append([a, b])
    return out

base = newyear._frame
def inner(i, k, frames, marks, t0, level=None):
    MARKS[:] = marks; CUR_FN[0] = film.SHOTS[i][0]
    return base(i, k, frames, [(a, b, "") for a, b in merge(marks)], t0, level)
newyear._frame = inner
```

Changes of `action` (walk to talk, talk to think) also jump. Ease them with `set_arm` over 0.2 s. [sketch]

## 7. Pacing

- `timed()` shares all spare time equally, adding silence after every line to reach 105 s. Check the printed "speech and gaps" figure. Give the spare frames to the gasp, the walk-in and the final nap, or let the film run shorter. [code]
- Change pose, prop or framing every 1.5 to 2 s. The long explanation lines (`walk_in`, `groom`, `nosy`) need a new beat per sentence, triggered with `said()`. [sketch]
- Time sound effects and the phone screen from the same word. The buzz is at a fixed 3.6 s while the screen lights at a fraction of the shot, so they can drift apart. [code]

## 8. Contact shadows [ran]

Only the sun casts shadows, and it is weak at night and indoors. A flat dark ellipsoid under each actor grounds them well.

```python
def shadow(o, x, z, r=.75, col="1c3a24"):        # darker floor colour of that set
    world.Node(o).ball((x, .012, z), (r * 2, .03, r * 1.3), col)
```

## 9. Things that read as glitches

- `film.life` draws pink, blue and yellow pills that float in front of faces and chests. Replace it: `film.life = lambda o, t, outdoors: None`, or keep a few small ones behind the actors. [ran: seen in test frames]
- `bits` confetti in `dunbar` lands as litter on the forest floor. Use leaves or drop it. [seen]
- The lying sleeper reads as a stack of blocks. Sitting him against the tree with `sit()`, head tipped and lids shut, keeps the face to camera. Add a thin dark lash line, or shut lids look like square glasses. [ran: pose and lids; lash line not run]
- The `pies` bars were unreadable in the stills. `gossip.py` has since darkened them; check a new still. [seen]

## Traps when reusing files

- Importing `newyear` replaces `film.frame_bytes`, `CUTS` and `WIDE`. Mouths stay shut unless speaking shots are listed in `newyear.SPEAKS`.
- `film.voices()` writes `build/{i}.wav`, so do not run two films in one folder at once.
- `film.squash` assumes upright boxes, so pose after `man`, never before.
- A new render loop should keep its own `build/` subfolder and clear it after animation changes.

## Render cost

Best of 5 test frames at 1080x1920 on a shared 2-core machine, so treat as rough:

| Frame | Trace, seconds |
|---|---|
| Night forest, two actors (361 objects) | 0.37 |
| Same with two blob shadows | 0.38 |
| Same, close-up | 0.58 |
| Meadow | 0.36 |
| Bedroom | 0.59 |
| Street | 0.80 |

Glow adds about 0.05 s. At roughly 0.55 s a frame, 105 s (2,520 frames) is about 23 minutes plus voice and encoding. Posing, grounding and camera changes are arithmetic on the scene data and add nothing noticeable. Stay at 24 fps.
