# Grug animation and voice review

Scope: `youtube-/` (`make_video.py`, `world.py`, `render.c`, `docs/index.html`, `BRAND.md`) and `grug/film.py`. Nothing else was modified. No web calls. Sketches are starting points, not finished patches.

## 1. Why it feels slow and stiff (measured)

| Finding | Evidence |
|---|---|
| Long shots | 26 shots in 105.6 s, average 4.1 s, longest 6.0 s. Each shot is one linear camera move. |
| Lots of air | About 80 s of speech in 105.6 s. About a quarter of the film is lead-in and tail. |
| Little moves on screen | In the top 140 of 240 rows (captions excluded) the median frame changes 3% of pixels. 27% of frames change under 2%. |
| Stiff limbs | Legs and arms are single rigid pieces in `world.person` (no knees or elbows). |
| Feet slide | A walk swing covers about 2 units/s, but `patrol` moves Grug about 0.9 units/s and `make_video` about 0.3. |
| Mouth moves in silence | `frame_bytes` sets `talk` until `dur - .5`, but tails are 2.0 s (`smash`) and 2.5 s (`outro`), so he mouths for 1.5 to 2 s after the line ends. |
| Mouth not tied to sound | `mouth = abs(sin(t*15))*abs(sin(t*6.1))`. |
| Robot voice | `film.py` uses ffmpeg `flite` (`voice=rms`) with guessed word times. It does not use edge-tts. |
| Static world | Sets take no time argument: trees, clouds, fireflies and windows never move. |
| Two code bases | `grug/world.py` and `grug/make_video.py` are older than the repo copies. The film's Grug has no club, and keeps the cloth grain that BRAND.md forbids. |

## 2. Priority list

| # | Change | Effect | Effort | Render cost |
|---|---|---|---|---|
| 1 | Cut more often, trim air, fix silent mouthing | Very high | Small | Same or less |
| 2 | Human voice (edge-tts, phrasing, pauses, script wording) | Very high | Small to medium | None |
| 3 | Knees, elbows, planted feet | High | Medium | About the same |
| 4 | Anticipation, squash/stretch, overshoot | High | Small to medium | None |
| 5 | Camera language (punch-ins, shake, tracking) | High | Small | None |
| 6 | Face acting and audio lip sync | High | Medium | Negligible |
| 7 | Particles, ambient motion, firelight | High | Small to medium | Low |
| 8 | Props and sets | Medium to high | Ongoing | Low to medium |
| 9 | 30 fps, parallel render on Actions | Low visual, saves waiting | Small | +25% for 30 fps |
| 10 | Merge film features into the repo | Needed to ship | Medium | None |

Do 1, 2, 4 and 5 first, then render a 15 s test before doing the rest.

## 3. Sketches

### 1. Cuts and pacing
Aim for a new framing every 1.2 to 2.5 s. A cut inside one voice line costs nothing: only the camera changes.

```python
def cuts(lt, marks, plan):
    """plan = [(word_index, eye, target, fov_degrees), ...], first index 0"""
    cur = plan[0]
    for c in plan:
        if lt >= marks[c[0]][0]:
            cur = c
    t0 = marks[cur[0]][0] if cur[0] else 0.0
    return cur[1], cur[2], cur[3], lt - t0      # time since the cut
```

- Tail: 0.15 to 0.25 s by default. Keep long tails only where there is action (smash, tiger), and fill them.
- Talk only during words: `talk = any(a - .05 <= lt <= b + .05 for a, b, _ in marks)`. This needs the real word ends from edge-tts.
- Hook: start shot 1 already in motion (the tiger lunging, or a snap zoom on the eyes), not a slow push on a sleeper.

### 3. Knees, elbows, planted feet
In `world.person`, replace each rigid limb with two joints. Positive pitch swings a hanging limb backward.

```python
for k in (-1, 1):
    hip = root.joint((k*.2, .86, 0), pitch=-leg[k])
    hip.box((0, -.21, 0), (.37, .46, .38), look["pants"], r=.1)
    kn = hip.joint((0, -.43, 0), pitch=knee[k])            # bends back
    kn.box((0, -.17, 0), (.34, .42, .35), look["pants"], r=.1)
    kn.box((0, -.29, .03), (.37, .24, .44), look["shoes"], r=.09)
    sh = body.joint((k*.58, .82, 0), pitch=-arm[k][0], roll=k*arm[k][1])
    sh.box((0, -.17, 0), (.3, .44, .34), look["shirt"], r=.1)
    el = sh.joint((0, -.40, 0), pitch=-elbow[k])           # bends forward
    el.box((0, -.21, 0), (.28, .40, .31), look["skin"], r=.1)
    if k == -1: hand = el        # parent the club here, not to a copy of the shoulder
```

Drive the walk from distance travelled, so feet stop sliding:

```python
STRIDE = 4 * .86 * math.sin(amp)        # ground covered in one full cycle
ph = math.tau * dist_travelled / STRIDE
leg[k]  = amp * k * math.sin(ph)
knee[k] = 1.3 * amp * max(0, k * math.cos(ph))          # lift on the forward swing
y       = .06 * abs(math.cos(ph))                        # highest when legs pass
arm[k]  = [-amp * k * math.sin(ph - .4), .12]            # arms lag
elbow[k] = .35 + .3 * max(0, -k * math.sin(ph - .7))
```

Knees also allow real sitting, crouching and sleeping. `sleep_shot` currently fakes it by sinking him 0.55 into the ground.

### 4. Squash/stretch, anticipation, overshoot
Apply after building a character, so no rig change is needed:

```python
def squash(out, first, foot, sy):
    s = np.array([1/math.sqrt(sy), sy, 1/math.sqrt(sy)])     # keeps volume
    foot = np.array(foot, float)
    for b in out[first:]:
        m = np.array(b[6:15]).reshape(3, 3)
        b[0:3] = foot + (np.array(b[0:3]) - foot) * s
        for i in range(3):
            b[3+i] *= np.linalg.norm(s * m[:, i])
        if b[19] > 0:
            b[19] = min(b[19] * min(s), min(b[3:6]) * .98)

def clamp(x): return min(max(x, 0.0), 1.0)
def back_out(x, k=1.7):                  # overshoots, then settles
    x = clamp(x) - 1
    return 1 + x*x*((k+1)*x + k)
def spring(t, f=3.5, d=7):               # wobble after a hit; 0 before it
    return math.exp(-d*t) * math.cos(math.tau*f*t) if t >= 0 else 0.0

def jump(lt):                            # returns (height, scale_y)
    if lt < .14: return 0.0, 1 - .22*math.sin(lt/.14*math.pi/2)        # crouch first
    if lt < .60:
        u = (lt - .14)/.46
        return .75*4*u*(1-u), 1 + .18*abs(1 - 2*u)                     # stretch
    return 0.0, 1 - .22*spring(lt - .60)                               # land and wobble
```

Use the same pattern everywhere:
- Anticipation: before a point, smash or run, move 2 to 4 frames the opposite way.
- Overshoot: replace on/off pose switches (the `action` flips in `no_walls` and `jackpot` snap in one frame) with `lerp(old, new, back_out((lt-t0)/.25))`.
- Follow-through: beard, hair and club use the body motion sampled 0.08 s earlier.
- Smear: on the fastest 2 frames of the club swing, stretch the club box along its path.
- Props too: bush pop, phone slam, berry burst.

### 5. Camera (free)
FOV is already in the camera block, so zooms need no `render.c` change.

```python
def cam(eye, tgt, fov, t, lt, hit=None, hand=.02):
    eye, tgt = np.array(eye, float), np.array(tgt, float)
    punch = 1 - .08*spring(lt, 2.5, 9)                 # pop on every cut
    drift = hand*np.array([math.sin(t*1.7)+.5*math.sin(t*3.1), math.sin(t*2.3), 0])
    sh = .18*spring(lt - hit, 14, 9) if hit is not None else 0.0
    off = drift + np.array([sh, -.7*sh, 0])
    return tuple(eye + off), tuple(tgt + off), math.radians(fov*punch)
```

`frame_bytes` must then use the returned FOV instead of the fixed `radians(50)`.

- Vary shot size hard: full body, then eyes only (fov 22), then a low angle looking up at the tiger.
- Track running characters; whip pan between meadow and bedroom (2 or 3 frames of `cv2.blur(img, (151, 1))`).
- Dutch tilt: `cv2.warpAffine` rotation with about 1.06 zoom, before the caption is drawn.
- Impact: 1 or 2 white frames, then hold the frame for 3 frames on `smash`. Held frames are not re-rendered.

### 6. Face and lip sync
Lip sync from the real audio:

```python
def envelope(samples, sr=24000, fps=24):          # float audio in -1..1
    n = sr // fps
    rms = np.array([np.sqrt(np.mean(samples[i:i+n]**2)) for i in range(0, len(samples), n)])
    return np.clip(rms / (np.percentile(rms, 95) + 1e-9), 0, 1)
# pass mouth=env[frame] into person() in place of the sine formula
```

- Three mouth shapes by level: closed, small round, wide with teeth.
- Eyelids: skin-coloured boxes over the eyes with a `lid` value from 0 to 1 (sleepy, suspicious, blink that closes and opens over 3 frames).
- Add moods: surprised, sleepy, smug, sad, delighted. Today there are only happy, scared and angry.
- `look=(x, y)` argument: pupils and head turn to the phone, bush or tiger, eyes leading the head by about 3 frames.
- Brows rise on stressed words. Cheeks or tongue only if close-ups need them.
- Cartoon marks above the head: `!`, `?`, sweat drop, thought bubble with a tiny tiger or phone inside.

### 7. Particles, ambient motion, light

```python
def puff(out, origin, age, seed, n=10, colour="d9c9a0"):     # dust on steps, landings, smash
    if not 0 <= age < .5: return
    r = random.Random(seed)
    for _ in range(n):
        a, v = r.uniform(0, math.tau), r.uniform(.5, 1.6)
        d = .22 * (1 - age/.5)
        p = (origin[0] + math.cos(a)*v*age, origin[1] + .5*age, origin[2] + math.sin(a)*v*age)
        Node(out).ball(p, (d, d, d), colour, glow=.9)

def firelight(out, x, z, t):
    f = .85 + .1*math.sin(t*13) + .05*math.sin(t*31)
    c = "%02x%02x%02x" % (int(255*f), int(150*f), int(50*f))
    Node(out).ball((x, .45, z), (.2, .2, .2), c, glow=1.25)
```

- The campfire currently lights nothing: `render.c` only treats objects with `glow>1.2` as lights, and the flames are 1.15. A flickering light is a large night-scene win. The limit is 14 lights.
- Keep particles emissive (`glow>0`). Measured: 200 emissive particles added about nothing; 200 lit ones added about 0.19 s per frame.
- Pass `t` into the sets: swaying tree crowns, drifting clouds, moving fireflies, flying birds and butterflies, grass tufts, twinkling window and garland, falling leaves.
- Breathing and weight shifts on every idle character, including the tiger.

### 8. Props and sets
In order of use to this channel: cave interior (already a BRAND.md to-do), rocks and boulders, spear, meat on a stick, fruit, cave painting that comes alive, drum, mammoth, birds, fish and river, sleeping furs, alarm clock, notification bubbles, sofa and desk, a second and third cave person with different hair and size. Put them in a `props.py` as `prop(out, x, z, t, state)` so both pipelines use them.

### 9. Frame rate and render cost

Measured here (2 cores, 1080x1920, 12 film shots sampled):

| Stage | Seconds per frame |
|---|---|
| Ray trace | 0.40 average, 0.23 to 0.80 by shot |
| Glow | about 0.05 |
| Caption, scene building | under 0.01 |
| x264 (synthetic test image) | about 0.03 |
| Trace only at 720x1280 / 540x960 | 0.20 / 0.11 |

Bedroom shots were among the slowest. About 0.47 s per frame gives:

| Version | Frames | Estimate on this machine |
|---|---|---|
| Current film, 24 fps | 2534 | about 20 min |
| Trimmed to 90 s, 24 fps | 2160 | about 17 min |
| Trimmed to 90 s, 30 fps | 2700 | about 21 min |
| 60 fps | 2.5x the 24 fps cost | not worth it |

- Fps is not the main problem. Stay at 24 until the motion is good, then try 30.
- No motion blur by supersampling (it multiplies the cost). Use smears.
- Preview at 540x960 (`render` takes the size; `film.py` hardcodes `W, H`, so make them env vars).
- `film.py` skips any existing `build/s{i}.mp4`. Delete them after changing animation, or you will see old shots.
- GitHub Actions: from memory, not checked, `ubuntu-latest` has 4 vCPU for public repos and 2 for private, and private repos have a limited monthly quota. Time one run before relying on these numbers.
- Split shots across a matrix: wall-clock falls roughly with job count, total minutes do not. Voice must be generated once in a first job and passed on as an artifact.
- `video.yml` also runs every day at 09:07 SAST and re-renders the same `script.txt`. Remove the `schedule` block unless that is wanted.

### 10. Getting it into the product
The web page and workflow run `make_video.py`, not `film.py`. Move the rig, face, props, particles and camera into `world.py` and a small `anim.py`, then let `make_video.py` pick cuts and sound effects from tags. It also has no music or effects at all; `film.py`'s `mix()` can be moved across.

## 4. Voice: more human storyteller

Current `lively` = rate +18%, pitch +10 Hz, swing 8. After the per-line rotation (0, +4, -4 Hz) and punctuation, lines reach +26% and +22 Hz; `hype` can reach +37 Hz. Fast, raised and changing by line number rather than meaning tends to sound synthetic.

Suggested starting values, to judge by ear:

```python
ENERGY = {"calm": (-4, 0, 2), "lively": (4, 2, 4), "hype": (12, 5, 6)}
STYLE = {            # added to the base: (rate %, pitch Hz, pause after, seconds)
    "hook":    (-4,  1, .45),
    "setup":   ( 0,  0, .25),
    "tension": (-10, -3, .55),
    "punch":   ( 6,  4, .60),
    "aside":   ( 8, -2, .20),
}
```

Replace `pitch += (0, 1, -1)[no % 3] * swing // 2` with a style chosen by a tag or by punctuation.

Pauses: as far as I know edge-tts no longer accepts custom SSML (`<break>`), so make pauses yourself. edge-tts is not installed here, so none of this was run.

```python
async def speak_phrases(text, shot, style):
    pcm, marks, t = b"", [], 0.0
    parts = [p for p in re.split(r"(?<=[.!?…])\s+", text) if p]
    for i, part in enumerate(parts):
        wav = f"build/{shot['no']}_{i}.wav"
        m = await speak(part, wav, shot)        # extend speak() to add style rate and pitch
        with wave.open(wav) as f: a = f.readframes(f.getnframes())
        i0 = int(max(0, m[0][0] - .03)*24000)*2
        i1 = int((m[-1][1] + .12)*24000)*2
        clip = a[i0:i1]
        gap = style[2] if i == len(parts) - 1 else .28
        marks += [(t + s - i0/48000, t + e - i0/48000, w) for s, e, w in m]
        clip += b"\0\0" * int(gap*24000)
        pcm += clip
        t += len(clip)/48000
    return pcm, marks
```

- In `main()`, remove the `marks[-1][1] + .18` trim for these clips, or it cuts the pause off.
- Split only at sentence ends or `…`. Splitting at every comma resets the intonation.
- Write for speech: contractions and fragments. "It is two in the morning" becomes "It's two a.m." and "Why can you not stop checking it?" becomes "So why can't you stop?". This is free and matters as much as the settings.
- Audition voices with the same three lines: `en-US-AndrewMultilingualNeural`, `en-US-BrianMultilingualNeural`, `en-US-AndrewNeural`. Check names with `edge-tts --list-voices`, and add the winner to the menu in `docs/index.html`.
- Processing: try the 3.2 kHz boost at +1.5 dB instead of +3, and compression 2:1 instead of 3:1.
- First step for the film: replace `flite` with this edge-tts path. It also gives real word timings for captions and lip sync.
- The most human option is a real narrator recording on a phone, with word timings from a speech-to-text tool.

## 5. Small fixes seen on the way
- `up_tree`: feet are at about y=2.11 but the branch top is 2.43, so they sink into it. Use about `y=2.4`.
- `docs/index.html` voice and energy menus must be updated with any new options.
- BRAND.md says 24 fps; update it if you move to 30.
