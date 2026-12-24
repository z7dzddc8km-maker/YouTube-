# Ancient Brain, Modern Life: channel guide
Read this first when you continue the project.

## Idea
An animated educational channel: a cartoon caveman connects ancient human behaviour to modern life.
Global audience, with a focus on American viewers.

## Look (keep this quality)
- Blocky 3D narrated story videos, rendered by `render.c`; sets and characters in `world.py`
- Vertical 1080x1920, 24 fps, soft glow, big one-word captions in Poppins Bold
- Voice: en-US-AndrewNeural, lively rather than monotone
- Caveman colours: skin #c8865a, hair and beard #3a2416, fur #e39a35, spots #5a3418
- Caveman finish: one solid shade per part, smooth edges, no fabric texture
- Title colours: white and #ffd23f with a black outline

## Assets
| Asset | File |
|---|---|
| Banner 2560x1440 | `docs/brand/banner.png` |
| Profile photo 800x800 | `docs/brand/profile.png` |
| Caveman, cave, campfire (source) | `brand/brand.py` |

The caveman is drawn by `brand/brand.py`. The video maker does not use him yet: its main character is still `HERO` in `world.py`.

## Commands
- Rebuild channel art: `python3 brand/brand.py` (needs gcc, numpy, opencv, pillow)
- Make a video: **Actions → Make video → Run workflow**, or the web page's **Make my video**
- Test without the voice service: `python3 make_video.py --test`

## Story prompt
    Write an original narrated story for a vertical video: a caveman connects one ancient
    human behaviour to modern life. Topic: <TOPIC>.
    12 to 20 lines, one short sentence per line, a strong hook in line 1, a surprise at the end.
    Lines may start with tags in square brackets: street night doors bedroom forest,
    wide mid close, happy scared angry, talk walk run wave point think jump.
    Reply with only the story lines.

## Video flow
Hook, the modern habit, the ancient reason for it, back to today, twist.

## Next improvements (suggestions)
- Make the caveman the video's main character, with a cave set
- Long videos: the video maker currently stops at 60 lines, so 18-minute scripts need more work
