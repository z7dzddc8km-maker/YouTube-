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
- Every video gets 4 researchers, 4 validators and 2 error hunters (`prompts/agents.md`). If they were not all run, say so.

**Picture and sound**
- Use the sharp blocky style in `blocky/` (see Look). Roblox is a reference for character shapes only.
- Very lively and animated, with more locations for depth.
- Natural voice, never robotic. Original music.
- Mouths move only for a character's own words.
- Clothes and hair move with the body. No glowing orbs inside or passing into characters.

**Delivery**
- Posted as YouTube Shorts and TikTok. Give a posting pack with every video: title, description, hashtags,
  pinned comment and a short TikTok caption. Every caption is under 100 characters.
- Suggest music that is doing well (`research/trends-2026-12.md`). Add copyrighted songs only in the app's sound picker.
- Everything must work from a phone, with free tools.
- Keep scripts, prompts and assets in this project.

## Main character
The caveman is the main character of every video. He is `CAVEMAN` in `world.py`, used by both the video maker and the channel art. His name is **Grug**.

Heads-up: DreamWorks' *The Croods* also has a caveman called Grug, so the channel is named Ancient Brain, Modern Life rather than after him.

## Second main character
**Dave** is the modern-day bloke (`GUY` in `film.py`: blue shirt, dark hair). Grug does the ancient version,
Dave does the modern one, and they make the same mistake.

## Look (keep this style: chosen by the owner, 25 December 2026)
- **Sharp blocky 3D** (not rounded): the shapes, textures and animation of "Count the Berries"
- **The original sunset colours**: salmon-to-orange sky, big yellow sun, warm greens and browns, fireflies
- **The original big round eyes** with a white glint, and a smile
- Vertical 1080x1920, 24 fps, soft glow, one-word captions in Poppins Bold, three quarters down
- Voice: en-US-AndrewNeural, lively rather than monotone
- Grug: skin #c8865a, hair and beard #3a2416, fur #e39a35, spots #5a3418. Dave: blue shirt, no beard
- The fish (or any surprise) stays hidden until the reveal
- Mouths move only for words a character says, never for the narrator

### Blocky assets (`blocky/`)
| File | What is in it |
|---|---|
| `kit.py` | Grug and Dave, mammoth, fish, club, berries, basket, valley, cave, props |
| `places.py` | city, office, shop, kitchen, beach, desert, snow, park |
| `story.py` | turns story lines into shots; also street, bedroom, doors, forest, night |
| `render.c` | the block renderer |

Story tags: a place (`valley cave night forest street city office shop kitchen bedroom beach desert snow park doors`),
a shot (`wide mid close`), a mood (`happy scared angry`), an action (`talk walk run wave point think jump`), `mammoth`.
The video maker (`make_video.py`) uses these. `film.py`, `newyear.py` and the channel art still use the older
rounded look in `world.py`.

## Assets
| Asset | File |
|---|---|
| Banner 2560x1440 (title and Grug stay inside the middle 1546x423) | `docs/brand/banner.png` |
| Profile photo 800x800 | `docs/brand/profile.png` |
| Caveman (source) | `world.py` |
| Cave and campfire (source) | `brand/brand.py` |
| Voice samples | `assets/voices/` |
| Blocky characters, props and places | `blocky/` |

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
