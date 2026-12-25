# Ancient Brain, Modern Life: channel guide
Read this first when you continue the project.

## Idea
Channel name: **Ancient Brain, Modern Life**.

An animated educational channel: a cartoon caveman connects ancient human behaviour to modern life.
Global audience, with a focus on American viewers.

## Owner's standing rules (apply without being asked)
**Story and facts**
- Popular topics likely to do well. Research and fact-check every one.
- A lively story that sounds like a person telling it. Include the background for each scene.
- About 2 minutes, unless the owner gives a length for that video.
- Audience: global, with a focus on American viewers.
- Every video gets the six-role team in `prompts/agents.md`; Claude animates and leads. If a role was not run, say so.

**Picture and sound**
- Use the rounded-edge blocky style of "Left on read" (see Look). Roblox is a reference for character shapes only.
- Very lively and animated, with more locations for depth.
- Natural voice, never robotic. Original music.
- Mouths move only for a character's own words.
- Clothes and hair move with the body. No glowing orbs inside or passing into characters.

**Quality bar** (owner, 25 December 2026, after the first "Tall Ones" render was rejected)
- Full, colourful backgrounds in every shot (houses, forest, paths, props). No bare fields or empty sky-and-ground.
- No glitches: nothing floating, detached or passing through anything.
- Run the six-role team before delivering, and watch the finished video. Do not call it good from small test pictures.
- Show the owner full-size test frames of the new look before the full render.

**Fuller world and detailed animals** (owner saved this look, 25 December 2026; test on branch `grug-test-15s`)
- Use `detail.py` in every new video: `night`, `meadow` and `bedroom` dress the sets (caves, campfire smoke, grass, rocks,
  flowers, clouds, birds, owl, bats, sleeping cat). Set `film.tiger = detail.tiger` and use `detail.mammoth`.
- Animals need real detail (fur, stripes, fangs, whiskers, claws, proper faces). The people stay as they are.
- More life and energy: many short shots, camera shake on hits, a sound bed (crickets, growl, heartbeat, thumps).
  `test15.py` is the worked example. Voice the owner liked: `en-US-AndrewMultilingualNeural`.

**Delivery**
- Posted as YouTube Shorts and TikTok. Give a posting pack with every video: title, description, hashtags,
  pinned comment and a short TikTok caption. Every caption is under 100 characters.
- Suggest music that is doing well (`research/trends-2026-12.md`). Add copyrighted songs only in the app's sound picker.
- Everything must work from a phone, with free tools.
- Keep scripts, prompts and assets in this project.

**Editing and animation reference** (owner, 25 December 2026)
- Follow `research/animation-reference.md` in every video: a new shot about every 2 seconds, a camera that keeps moving,
  small clear gestures, one-word pop captions, soft bright shading with mood by colour, wall-to-wall voice and music.
- Take the technique only. Never reuse the reference's story, characters, sets, footage or song.
- Backing loop available: `assets/music/original_bounce_112bpm.mp3`.

## Main character
The caveman is the main character of every video. He is `CAVEMAN` in `world.py`, used by both the video maker and the channel art. His name is **Grug**.

Heads-up: DreamWorks' *The Croods* also has a caveman called Grug, so the channel is named Ancient Brain, Modern Life rather than after him.

## Second main character
**Dave** is the modern-day bloke (`GUY` in `film.py`: blue shirt, dark hair). Grug does the ancient version,
Dave does the modern one, and they make the same mistake.

## Look (keep this style: chosen by the owner, 25 December 2026, after "Left on read")
- **Blocky 3D with rounded edges**, as in "Left on read": `world.py`, `film.py`, `render.c`
  (`leftonread.py` on branch `grug-left-on-read` is the worked example)
- The owner no longer wants the sharp-cornered style in `blocky/`
- Vertical 1080x1920, 24 fps, soft glow, one-word captions in Poppins Bold, three quarters down
- Voice: en-US-AndrewNeural, lively rather than monotone
- Grug: skin #c8865a, hair and beard #3a2416, fur #e39a35, spots #5a3418. Dave: blue shirt, no beard
- The fish (or any surprise) stays hidden until the reveal
- Mouths move only for words a character says, never for the narrator
- Check the animation closely before delivering: movement, clothes, effects

The quick **Make video** tool (`make_video.py`) still renders with `blocky/`, so do not use it for a
channel video until it is switched over.

## Assets
| Asset | File |
|---|---|
| Banner 2560x1440 (title and Grug stay inside the middle 1546x423) | `docs/brand/banner.png` |
| Profile photo 800x800 | `docs/brand/profile.png` |
| Caveman (source) | `world.py` |
| Cave and campfire (source) | `brand/brand.py` |
| Voice samples | `assets/voices/` |
| Characters and places | `world.py`, `film.py` |

## Commands
- Rebuild channel art: `python3 brand/brand.py` (needs gcc, numpy, opencv, pillow)
- Make a video: **Actions → Make video → Run workflow**, or the web page's **Make my video**
- Test without the voice service: `python3 make_video.py --test`

## Story prompt (for the quick Make video tool only; full films use `prompts/story.md`)
    Write an original narrated story for a vertical video: Grug, our caveman, connects one ancient
    human behaviour to modern life. Topic: <TOPIC>.
    12 to 20 lines, one short sentence per line, a strong hook in line 1, a surprise at the end.
    Lines may start with tags in square brackets: street night doors bedroom forest,
    wide mid close, happy scared angry, talk walk run wave point think jump.
    Reply with only the story lines.

## Start here for every new video
Read `prompts/production.md`, `prompts/agents.md`, `prompts/story.md` and `prompts/posting.md`.
Every video gets the team in `prompts/agents.md`. Research and fact-checks live in `research/`,
finished scripts in `scripts/`, voice samples in `assets/voices/`.

- The animated 2-minute Grug film: `film.py`, run by **Actions → Grug film → Run workflow**
- Video 2 (New Year's resolutions): `newyear.py`, script and posting pack in `scripts/grug-new-year.md`
- The owner wants it lively and very animated, with a human-sounding story and voice.

## Video flow
Hook, the modern habit, the ancient reason for it, back to today, twist.

## Next improvements (suggestions)
- Add a cave set to the videos
- Long videos: the video maker currently stops at 60 lines, so 18-minute scripts need more work
