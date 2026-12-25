# Ancient Brain, Modern Life: channel guide
Read this first when you continue the project.

## Idea
Channel name: **Ancient Brain, Modern Life**.

An animated educational channel: a cartoon caveman connects ancient human behaviour to modern life.
Global audience, with a focus on American viewers.

## Main character
The caveman is the main character of every video. He is `CAVEMAN` in `world.py`, used by both the video maker and the channel art. His name is **Grug**.

Heads-up: DreamWorks' *The Croods* also has a caveman called Grug, so the channel is named Ancient Brain, Modern Life rather than after him.

## Second main character
**Dave** is the modern-day bloke (`GUY` in `film.py`: blue shirt, dark hair). Grug does the ancient version,
Dave does the modern one, and they make the same mistake.

## Look (keep this quality)
- Blocky 3D narrated story videos, rendered by `render.c`; sets and characters in `world.py`
- Vertical 1080x1920, 24 fps, soft glow, big one-word captions in Poppins Bold
- Voice: en-US-AndrewNeural, lively rather than monotone
- Caveman colours: skin #c8865a, hair and beard #3a2416, fur #e39a35, spots #5a3418
- Caveman finish: one solid shade per part, smooth edges, no fabric texture
- Title colours: white and #ffd23f with a black outline

- Shapes: clean, chunky block-avatar style (Roblox is a reference for shapes only; the characters are our own).
  Big simple blocks with rounded edges, block hands, no fabric grain, no clusters of small balls for hair.
- The club is always gripped in a hand (`world.py`); for a hit, set `swing=(arm angle, club angle)`.

- Mouths: a character's mouth moves only for words that character says. It stays closed while the narrator talks.

## Assets
| Asset | File |
|---|---|
| Banner 2560x1440 (title and Grug stay inside the middle 1546x423) | `docs/brand/banner.png` |
| Profile photo 800x800 | `docs/brand/profile.png` |
| Caveman (source) | `world.py` |
| Cave and campfire (source) | `brand/brand.py` |

## Commands
- Rebuild channel art: `python3 brand/brand.py` (needs gcc, numpy, opencv, pillow)
- Make a video: **Actions → Make video → Run workflow**, or the web page's **Make my video**
- Test without the voice service: `python3 make_video.py --test`

## Story prompt
    Write an original narrated story for a vertical video: Grug, our caveman, connects one ancient
    human behaviour to modern life. Topic: <TOPIC>.
    12 to 20 lines, one short sentence per line, a strong hook in line 1, a surprise at the end.
    Lines may start with tags in square brackets: street night doors bedroom forest,
    wide mid close, happy scared angry, talk walk run wave point think jump.
    Reply with only the story lines.

## Start here for every new video
Read `prompts/production.md`, `prompts/agents.md`, `prompts/story.md` and `prompts/posting.md`.
Every video gets 4 researchers, 4 validators and 2 error hunters. Research and fact-checks live in `research/`,
finished scripts in `scripts/`, voice samples in `assets/voices/`.

- The animated 2-minute Grug film: `film.py`, run by **Actions → Grug film → Run workflow**
- Video 2 (New Year's resolutions): `newyear.py`, script and posting pack in `scripts/grug-new-year.md`
- The owner wants it lively and very animated, with a human-sounding story and voice.

## Video flow
Hook, the modern habit, the ancient reason for it, back to today, twist.

## Next improvements (suggestions)
- Add a cave set to the videos
- Long videos: the video maker currently stops at 60 lines, so 18-minute scripts need more work

## Learning from YouTube videos
- Get a transcript: web page `docs/watch.html`, or **Actions → Read video → Run workflow**.
- The transcript is kept as a run download for 1 day. This project is public, so never commit other people's transcripts.
- Save what was learned in our own words in `research/videos/`, with the video link.
