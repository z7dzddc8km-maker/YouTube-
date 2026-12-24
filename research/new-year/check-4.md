# Check 4: platform rules and posting pack for scripts/grug-new-year.md
Checked 24 December 2026. 8 of 8 web calls used (3 fetches refused, 2 searches, 3 pages read). Pages were read through a summarising tool from stored copies, so quotes are not checked against the raw page.

## Pages read
- [L] Three-minute Shorts (copy of 17 Dec 2026): https://support.google.com/youtube/answer/15424877?amp=&hl=en-GB
- [D] GenAI disclosure (copy of 21 Dec 2026): https://support.google.com/youtube/answer/14328491?hl=en&co=GENIE.Platform%3DDesktop
- [K] Made for kids (copy of 21 Dec 2026): https://support.google.com/youtube/answer/9528076

Not read: the hashtag page (a search found https://support.google.com/youtube/answer/6390658?hl=en, no calls left), any TikTok or Instagram rule, and the script's science sources (Dai, discounting, Oscarsson, Surrey).

## Platform rules
| Item | Verdict | Finding |
|---|---|---|
| Length (~2 min) | SUPPORTED | Square or vertical up to 3 minutes is a Short [L]. The script is 276 words, about 97-127 s at 130-170 words a minute (my estimate, before pauses). Time the real narration. 16:9 would not be a Short. |
| Music claims | SUPPORTED | A Short over 1 minute with any active Content ID claim is blocked globally until resolved [L]. Audio Library royalty-free tracks do not receive claims [L]. Picker songs are often limited to 90 s, some to 60 or 30 s [L]. Use Audio Library or your own music. |
| AI disclosure, animation | SUPPORTED | Clearly unrealistic, fully animated content does not need disclosure [D]. |
| AI disclosure, synthetic narration | NOT SETTLED | [D] does not directly address generic text-to-speech narration. Cloning your own voice needs no disclosure. Do not claim "no disclosure required". Judgement: tick it if the voice could pass for a real person. |
| AI disclosure, music | SOFTEN (if AI music is used) | "AI generated music" is listed as needing disclosure [D]. The summary also tied this to music being the main focus, so the scope for background music is unclear. |
| Made for kids | SUPPORTED (factors); judgement for this video | Animation is a factor, not decisive by itself; "animated content that appeals to everyone" is a general-audience example [K]. This is about adult resolutions, so "not made for kids" looks right (my judgement). Caveman, simple story and the second-breakfast joke are not a guarantee; keep it aimed at adults. The creator is responsible for the setting [K]. |

## Posting pack
| Item | Verdict | Note / rewording |
|---|---|---|
| Title (55 chars) | SOFTEN | States the slip as universal and promises one reason. Use: "Why New Year's Resolutions Can Slip (Ask Grug) #shorts". |
| Description: "Day one... Day three it's raining. Grug knows the feeling." | STORY | Keep. |
| Description: "Fresh dates help people start" | SOFTEN (source not opened) | The script's own note says diet searches and gym visits rose after such dates. Use: "A fresh date can nudge people to start". |
| Description: "sticking with it is another job" | Advice | Fine as framing. Not a measured finding. |
| Description: "Pick one thing, and decide when and where..." | Advice, not checked | Fine as a suggestion. Do not add "this works". |
| Description: "Follow for more Grug." | No factual claim | Keep. |
| Hashtags (6) | NOT CHECKED | No rule verified. #shorts appears in both title and hashtags, which is redundant. #psychology is fair only if the script's sources pass a separate check. |
| Pinned comment (66 chars) | No factual claim | Keep. |
| Short caption | SUPPORTED on length; STORY | 65 characters (66 in UTF-16 units), under 100. |

Suggested description: "Day one you're unstoppable. Day three it's raining. Grug knows the feeling. A fresh date can nudge you to start, but sticking with it is another job. Try this: pick one thing, and decide when and where you'll do it. Follow for more Grug."

## Still open
- The factual lines in the script (L6, L7, L10, L13, L16, L18) were not verified in this check.
- L13 "over half of those who answered said" is self-reported and should stay worded that way; confirm the figure against the paper.

## Added after reading BRAND.md, prompts/posting.md and film.py
- Posting pack has all five items posting.md asks for. The short caption meets the 100-character rule. posting.md also requires the posting text to pass the same fact-check as the script, which is not complete (see Still open).
- film.py synthesises its music in code (lines 371-411, partly read by search). If the New Year film reuses it, no outside tracks or AI music generator are involved in those lines, so claim risk looks low (my judgement, not a guarantee).
- film.py uses the Andrew voice through edge-tts, a synthetic narrator. The disclosure verdict above (NOT SETTLED) applies. Terms for using that voice commercially were not checked.
