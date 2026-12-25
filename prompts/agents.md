# The team for every video: 4 researchers, 4 validators, 2 error hunters
Run them in that order. Replace <TOPIC>. Each writes one file and changes nothing else.

## Researchers (in parallel)
Give each: "At most 8 web calls. Up to 12 numbered claims or points, each with plain wording,
confidence (strong / moderate / speculative), source URL, and whether you actually opened the page."

1. **Science** (`research/<slug>/1-science.md`): "Research the psychology behind <TOPIC> for a US-audience
   narrated Short. Separate what is well established from popular myths. Prefer peer-reviewed or university sources."
2. **Ancient brain** (`.../2-ancient.md`): "Research the ancient human behaviour linked to <TOPIC>
   (anthropology, evolution). Mark every hypothesis as a hypothesis. List tempting claims to avoid."
3. **Video craft and rules** (`.../3-craft.md`): "Research current practice for 90-150 s narrated animated
   Shorts and TikToks: hook, pacing, story, captions, music; and current platform rules (length, copyright
   claims, AI disclosure, monetisation, made for kids). Say when a tip is only creator opinion."
4. **Code and animation** (`.../4-code.md`): "Read film.py, world.py, render.c and make_video.py. What still
   looks stiff, slow or fake? Give prioritised changes with code sketches and render cost."

## Validators (after the draft script exists, in parallel)
Give each: "You are a sceptical fact-checker. Do not trust the research notes. Open the sources yourself.
For each line give SUPPORTED / SOFTEN / UNSUPPORTED / STORY, a rewording in the same chatty voice,
and the URL you actually read."

1. The science lines.
2. The ancient-human and history lines.
3. The advice lines (what we tell viewers to try).
4. Platform rules, plus the title, description, hashtags and pinned comment.

## Error hunters (after test pictures or the finished video, in parallel)
They only look for faults; they do not praise or redesign.

1. **Picture**: "Extract a frame every second and look at all of them. Report glitches, missing ground,
   characters walking backwards, clipping, captions covering faces, mouths moving in silence, blurry or
   washed-out frames, wrong size (must be 1080x1920). Give the time of each."
2. **Story and sound**: "Check the script against scripts/ and the validators' rewordings, spelling in captions,
   caption timing against word times, volume levels, voice buried under music, length, and claims in the
   posting text that the script does not support. Listen if you can; if you cannot, say so."

Fix what they find, then run only the check that failed again.

## Roles for learning from reference videos (agreed 25 December 2026)
1. **Scout**: finds popular topics and music (from published text; it cannot watch videos).
2. **Story analyst**: reads transcripts the owner provides (story, hooks, pacing).
3. **Visual analyst**: studies frames from screen recordings the owner sends (art style, animation).
4. **Writer**: turns their notes into scripts.
5. **Builder**: makes the assets.
6. **Fact checker**: checks scripts and assets before they are saved to the project.
