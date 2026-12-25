# How to make each video
The team and their exact prompts are in `agents.md`: 4 researchers, 4 validators, 2 error hunters.

1. **Research** (4 in parallel).
2. **Draft the script** with `story.md`. Every episode needs its own plot and ending.
3. **Validate** (4 in parallel), then soften or cut what the sources do not support.
4. **Animate** in the style of `film.py` and `world.py`, one scene per story beat.
   Do not use the sharp-cornered `blocky/` style.
5. **Test pictures**: `python3 film.py stills --test`, and look at them.
6. **Render**: Actions → Grug film → Run workflow.
7. **Error hunt** (2 in parallel); fix and render again if needed.
8. **Post** with the pack in `posting.md`.

## What made video 1 work (keep it)
| Part | Setting | Where |
|---|---|---|
| Picture | 1080x1920, 24 fps, ray-traced rounded blocks, soft glow | `render.c`, `make_video.py` |
| Characters | knees and elbows (`bend`), mouth follows the voice | `world.py` |
| Cuts | new framing about every 1.6 s with a small punch-in and hand-held drift | `film.py` `camera` |
| Life | squash and stretch, breathing, dust, fireflies, confetti, camp fire | `film.py` |
| Tiger | built head first and turned to the way it travels | `film.py` `tiger` |
| Voice | edge-tts en-US-AndrewNeural, rate +5%, pitch +2 Hz | `film.py` |
| Captions | one word at a time, Poppins Bold, three quarters down | `make_video.py` |
| Music | original drum beat plus a light melody, dips under the voice; own sound effects | `film.py` `mix` |

## Lessons from the owner's feedback
- No flat polygon style, disappearing ground or blur.
- No robot voice.
- Stories must sound like a person telling them, not a list of facts.
- More movement than feels necessary: still or slow shots read as dead.
- Clothes and hair must move with the body. Attach them to the body and head joints, never at a fixed spot
  (seen on Oona in the left-on-read video: she ran and her dress stayed behind).
- No glowing orbs forming inside or passing into a character: keep fireflies, hair clips and effects clear of people.
- Check the animation closely in every video (owner, 25 December 2026).
- Error hunters check running and walking shots frame by frame for both.
