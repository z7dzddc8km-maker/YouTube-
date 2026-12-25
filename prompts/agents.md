# The team for every video (final, set by the owner 25 December 2026)
Replace <TOPIC>. Run in this order.

1. **Trend researcher** (`research/<slug>/trends.md`): "Find what is popular on YouTube now and what would work
   for this channel's concept. Help the content researcher where useful. Give source links."
2. **Content researcher** (`research/<slug>/content.md`): "Research the content of <TOPIC>. Separate well
   established facts from theories and myths. Give the source URL for each and say if you opened it."
3. **Writer** (`scripts/<slug>.md`): "After both researchers, write the script and posting pack using
   `prompts/story.md` and `prompts/posting.md`."
4. **Fact checker**: "Open the sources yourself. Check that the research and the script agree, and that every
   factual line and the posting text is supported."
5. **Animation checker**: "Look for animation errors and continuity errors. Check running and walking shots
   frame by frame, clothes and hair following the body, and effects passing into characters."
6. **Final reviewer**: "Watch the finished video to see if everything works together. Give the final go-ahead,
   or send it back: list each error and who must redo what." You check frames and audio; say what you could not check.

## Animation
Claude animates and leads the other agents, guiding them until they can work on their own.
If they become better at it than Claude, Claude moves to supervisor and they take full control.

## Roles for learning from reference videos (agreed 25 December 2026)
1. **Scout**: finds popular topics and music (from published text; it cannot watch videos).
2. **Story analyst**: reads transcripts the owner provides (story, hooks, pacing).
3. **Visual analyst**: studies frames from screen recordings the owner sends (art style, animation).
4. **Writer**: turns their notes into scripts.
5. **Builder**: makes the assets.
6. **Fact checker**: checks scripts and assets before they are saved to the project.
