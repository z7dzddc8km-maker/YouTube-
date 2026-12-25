# All videos, in one place

## Owner's request for a new video
The owner should only need to give a topic. Read `BRAND.md`, everything in `prompts/`, and this file first,
and apply them without asking the owner to repeat them.

| Video | Script and posting pack | Code | Branch |
|---|---|---|---|
| Why you can't stop checking your phone | `scripts/grug-phone.md` | `film.py` | main |
| New Year's resolutions | `scripts/grug-new-year.md` | `newyear.py` | main (also `grug-new-year`) |
| Room for dessert | `scripts/grug-dessert.md` | script only | main |
| Count the Berries | `scripts/grug-count-the-berries.md` | `berries/berries.py` | main (also `grug-berries`) |
| Gossip | `scripts/grug-gossip.md` | `gossip.py`, `blocks.c` | `grug-gossip` |
| Left on read | `scripts/grug-left-on-read.md` | `leftonread.py` | `grug-left-on-read` |
| Chloe and the Rainbow Unicorn | `scripts/chloe-unicorn.md` | `chloe/` | `chloe-unicorn` |
| Style test (saved look, not a post) | script inside the code | `test15.py`, `detail.py` | main (render on `grug-test-15s`) |

To read a file on another branch: `git fetch origin <branch>`, then `git show FETCH_HEAD:<path>`.
Add a row here for every new video.
"Left on read" is the style the owner wants. The video itself needs no changes.

Assets: `docs/brand/` (banner, profile), `assets/voices/` (voice samples), `world.py` and `film.py` (characters, places).
