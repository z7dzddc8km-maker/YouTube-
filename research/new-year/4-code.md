# Code and animation review for video 2 (New Year's resolutions)

**How checked.** Read the code, rendered 3 frames of each of the 24 shots at 1080x1920 on a 2-core machine with the silent test voice, and tried patches on a copy in `/tmp`. Shot lengths below use the stand-in timing (0.3 s a word, 106.7 s in total), so Andrew's real timing will differ. Nothing was judged from a finished video or by ear.

**Cost.** Today: 0.48 s a frame on average (0.31 to 0.69), with glow and caption. A 120 s film is 2,880 frames, about 23 minutes plus encoding and voice.

**Tags.** [ran] = the sketch's core was run in the copy. [sketch] = not run.

Order: 1-2 set up video 2 safely, 3-8 are the biggest visible faults, 9-12 are polish and speed.

## 1. Reuse `film.py` from `newyear.py`, with no edit to `film.py` [ran, except `mix` and the render loop]

`import film` works: the render only starts under `__main__`. Run it from the repo root, because `make_video.py`, `render.c` and `build/` are relative paths.

```python
import film, world
from film import FPS, man, meadow, night, fire, bits, ease

film.SHOTS = [(hook, "..."), (gym, "...")]    # every film function reads this global
CUR = {}
_bytes = film.frame_bytes
def frame_bytes(i, k, frames, marks, t0, level=None):
    CUR.update(marks=marks)                   # lets camera() and scenes see word times
    return _bytes(i, k, frames, marks, t0, level)
film.frame_bytes, film.camera = frame_bytes, camera     # camera: see point 5
```

Traps:
- **Shot cache.** `film.py` skips any existing `build/s{i}.mp4`. A copied render loop must use `build/ny/`, or video 2 can pick up video 1's shots. Delete that folder after any animation change.
- **`film.mix` cannot be reused as is.** It names video 1's functions and indexes `starts[10]` and `starts[14:18]`; with a new `SHOTS` it raised `IndexError`. Copy it into `newyear.py`, write `build/ny/mix.wav`, and place effects with `at(my_function)`.
- **`voices()`** still works, but its scared mood and longer tails are keyed to video 1's functions. Every new shot gets "happy" and a 0.2 s tail. Pad `data` afterwards where a gag needs to land.
- **Render loop.** Copy the `__main__` block (about 25 lines) and output `newyear.mp4`. `voices()` writes `build/{i}.wav`, so do not run both films in one folder at the same time.
- **Workflow.** `grug.yml` only runs `film.py`. Video 2 needs its own workflow, or an input to choose the file.

Render cost: none.

## 2. Keep video 1 identical when the rig changes [ran]

Put new behaviour in `world.py` behind optional `look` keys, and compare scene bytes before and after. No ray tracing is needed.

```python
# golden.py: python3 golden.py --test
import hashlib, numpy as np, film
data = film.voices(); st = np.cumsum([0] + [d[0] for d in data]); h = hashlib.sha256()
for i, (fr, m, a) in enumerate(data):
    for k in range(0, fr, 12):
        h.update(film.frame_bytes(i, k, fr, m, st[i] / film.FPS, .5))
print(h.hexdigest())
```

The hash stayed the same with the `gait`, `hold`, `gest` and `lid` patches below (it samples every 12th frame). It does not cover changes to `render.c`, glow or captions. Do not change `film.man`, `film.fire`, `film.camera`, `CUTS` or the sets in place.

## 3. Props are not held (the most fake thing on screen) [ran]

The phone floats in front of the face in `phone_close`, the giant phone in `feed` is not in either hand, and `put_away` carries it beside him. Video 2 will likely have dumbbells, a list or a salad.

```python
# world.person, just before "mouth = ..."
if look.get("hold"):
    look["hold"](forearm[1].joint((0, -.44, .01)))       # arm 1 = the free hand

# newyear.py
def holding(o):
    def draw(hand):
        film.phone(o, *(hand.pos + (0, .22, .12)), 0, .9)     # stays upright
    return draw
man(o, dict(GUY, hold=holding(o)), ...)
```

`film.squash` then moves the prop with the body. Needs `bend=True`. Render cost: negligible.

## 4. Feet slide [ran]

The walk cycle covers about 2.1 units a second. Actual speeds: `keep_looking` 0.5, `put_away` about 0.35 average, `search` and `patrol` about 1.2 to 1.4. Only `grug_visits` matches.

```python
# world.person, walk/run branch: replace ph * sp (legs, arms, bob, knees)
w = look.get("gait", ph * sp)

# newyear.py
def walk(x0, x1, k):
    x = x0 + (x1 - x0) * k
    return x, math.tau * abs(x - x0) / (4 * .86 * math.sin(.55))   # .55 walk, 1.0 run
x, gait = walk(-1.6, .2, min(p / .8, 1))
man(o, dict(GRUG, gait=gait), x, ...)
```

Use linear `k` (easing is fine now that legs follow distance). Render cost: none.

## 5. The camera loses the subject, and cuts ignore the words [ran]

In both `search` shots Grug is half out of frame at times. `CUTS` rotates and zooms around a fixed target, every shot starts on the same framing, and cuts fall on a timer.

```python
def camera(fn, eye, tgt, t, lt, dur):
    cuts = [0.0]
    for a, _, _ in CUR["marks"]:
        if a - cuts[-1] >= 1.5 and dur - a > .8: cuts.append(a)
    n = sum(c <= lt for c in cuts) - 1
    zoom, ang, lift = ((1.0,0,0), (.8,.22,.25), (1.12,-.2,0), (.86,-.25,.2))[n % 4]
    age = lt - cuts[n]
    zoom *= 1 + .09 * math.exp(-9 * age) - .02 * age
    e, g = np.array(eye, float), np.array(tgt, float); g[1] += lift
    return tuple(g + world.rot(ang) @ (e - g) * zoom), tuple(g)
```

Each scene must also return the character's position as its target, for example `(x, 1.6, 0)`. Add the old hand-held `drift` back to both values. Start `n` from the shot number if shots should open differently. Render cost: about the same; close-ups may cost a little more.

## 6. Arms and elbows snap on and off [ran]

Talking gestures switch fully between two poses whenever `talk` changes. The silent test has no gaps between words, so it hides this; real speech pauses will show it. Changes of `action` (walk to think) also jump in one frame.

```python
# world.person, talk branch
g = look.get("gest", 1.0 if talking else 0.0)
arm = {k: [(1-g)*r + g*a for r, a in zip(rest[k], up[k])] for k in (-1, 1)}
y = g * abs(s(ph * 6.5)) * .035
# elbows
g = look.get("gest", float(talking)) if action == "talk" else 1.0
elbow[k] = .35 + g * (.55 + .4 * s(ph * 5 + k))

# newyear.py: fades over 0.25 s either side of speech
def gest(lt, marks):
    gap = min((max(a - lt, lt - b, 0) for a, b, _ in marks), default=9)
    return max(0.0, 1 - gap / .25)
```

`rest` and `up` are the two pose tables now written inline. Render cost: none.

## 7. The jump has no anticipation and the hook does not "wake" [sketch]

`man` crouches for 0.12 s while `world.person` is already lifting him. `wake_shot` starts with him standing, though the line says your eyes pop open. For video 2, open lying or slumped and then burst up.

```python
def man2(o, look, x, z, t, lt, yaw=0, action="talk", mood="happy", talk=False, pre=.12):
    n0 = len(o)
    u = max(0, lt - pre)                       # hop starts after the crouch
    world.person(o, x, z, yaw, t, mood, look, action, talk, u)
    sy = (1 - .22 * math.sin(min(lt/pre, 1) * math.pi/2) if lt < pre else
          1.14 if u < .55 else 1 - .2 * math.exp(-7*(u-.55)) * math.cos(22*(u-.55)))
    film.squash(o, n0, x, z, sy if action == "jump" else 1 + .025 * math.sin(t*3))

def tip(o, first, pivot, angle):               # lie back, topple, sit up
    R, P = world.rot(pitch=angle), np.array(pivot, float)
    for b in o[first:]:
        b[0:3] = P + R @ (np.array(b[0:3]) - P)
        b[6:15] = (R @ np.array(b[6:15]).reshape(3, 3)).flatten()
```

`man2` leaves out `man`'s dust and `y` offset; copy them over if needed. Render cost: none.

## 8. Long holds with identical, wide-awake faces [ran: eyelids]

`camp` is about 15 s of three clones with the same grin, including the "sleepers". The last `feed` shot is about 12 s of one man and one screen. For video 2: a new action or prop every 3 s, no shot over 6 s (split the line), and vary body size, hair and fur between cave people.

```python
# world.person, inside the eye loop, after the pupils
lid = look.get("lid", 0)          # 0 open, .5 bored or sleepy, 1 shut
if lid > 0:
    hd.box((ex, .43 + .14*(1-lid), .41), (.29, .29*lid, .05), look["skin"], r=.02)
    if lid >= 1: hd.box((ex, .43, .44), (.2, .03, .02), hair, r=.01)   # lash line, not run
```

Half-closed reads well for "day 12 of the diet". Shut eyes look like blocks without the lash line. Also useful: a `look_at` key that shifts pupils and head toward the prop. Render cost: negligible.

## 9. The campfire lights nothing [ran]

`render.c` only treats `glow > 1.2` as a lamp; flames are 1.15. One extra ball turns a flat night scene into firelight, and it was the best-looking single change tried.

```python
def fire2(o, x, z, t):
    film.fire(o, x, z, t)
    world.Node(o).ball((x, .5 + .03*math.sin(t*13), z), (.2, .2, .2), "ff9a30", glow=1.25 + .04*math.sin(t*31))
```

The same works for fireworks at midnight (at most 14 lamps, range about 6 units). Render cost: not measurable with one lamp (0.38 to 0.37 s and 0.47 to 0.44 s, which is noise). Many lamps were not tested.

## 10. Continuity and snaps [sketch]

- The tiger scene is night, `up_tree` is bright day, then `camp` is night. Give each story beat one time of day.
- The tiger under the tree flips 180 degrees in one frame. Turn over a few frames: `heading = math.pi/2 * max(-1, min(1, 4*math.cos(t*1.5)))`.
- Gags need a beat: anticipation (2 to 4 frames the opposite way), then overshoot. `smash` does this well; copy it for a snapped treadmill or a thrown salad.

```python
def back_out(x, k=1.7):
    x = min(max(x, 0), 1) - 1
    return 1 + x*x*((k+1)*x + k)
```

Render cost: none.

## 11. Sets are frozen [ran]

Only particles and characters move; trees never do. Between cuts, 2 to 8% of pixels above the captions change per frame.

```python
def sway(scene, t):
    for b in scene[0]:
        if b[19] < 0 and b[18] == 0 and b[1] > 1.5:        # leaf balls, not the moon
            b[0] += .07 * math.sin(t*1.8 + b[2]*.7 + b[0]*.3)
    return scene
return sway(meadow(), t), eye, tgt
```

Add falling confetti or snow with `bits`-style emissive particles. For New Year, a countdown calendar or clock prop gives a clear time-passing device. Render cost: small; sway adds no objects.

## 12. Faster test loop and final render [sketch]

- `W, H` are hard-coded in `film.py`. In `newyear.py`, set `film.W, film.H = 540, 960` for drafts before calling `film.tracer()` or `film.shot_frame`. An earlier review measured the trace at about a quarter of the time at that size. Captions also need `film.mv["W"], film.mv["H"]` set, because `glow` and `caption` read `make_video.py`'s own globals.
- For stills, pick indexes from `len(film.SHOTS)`; video 1's `pick` list is fixed.
- If 23 minutes or more is too slow, split shots across a GitHub Actions matrix, with the voice generated once and shared.
- Stay at 24 fps.

Render cost: drafts much cheaper; the final is unchanged.

## Seen on the way (outside this task, not changed)
- `scripts/grug-phone.md` lines 15 to 18 contain leftover code such as `happy", "point"),`.
- `sleep_shot` and `sleeper_vs_tiger` are not used in `SHOTS`, so do not copy them as tested examples.
