# How to make each video
The team and their exact prompts are in `agents.md`.

1. **Trend research**, then **content research**.
2. **Writer** drafts the script with `story.md`. Every episode needs its own plot and ending.
3. **Fact checker** checks research and script together; soften or cut what the sources do not support.
4. **Animate** (Claude) in the style of `film.py` and `world.py`, one scene per story beat.
   Do not use the sharp-cornered `blocky/` style.
   Edit and animate as in `../research/animation-reference.md` (technique only).
5. **Test pictures**, then **render** on GitHub Actions.
6. **Animation checker** looks for errors and continuity problems.
7. **Final reviewer** gives the go-ahead, or lists what to redo and by whom.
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
- The animation checker checks running and walking shots frame by frame for both.
