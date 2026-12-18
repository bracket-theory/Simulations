# Sources — video 001

Accessed 18 December 2026.

## What we used

**OpenFootball (football.json)** — Premier League results, 2010-11 to 2025-26.
Sixteen `en.1.json` files, 380 matches each, 6,080 in total.

- Repository: https://github.com/openfootball/football.json
- File pattern: `https://raw.githubusercontent.com/openfootball/football.json/master/<season>/en.1.json`
- Licence: **CC0 1.0 Universal** (public domain, commercial use allowed),
  checked in the repository's `LICENSE.md` on the date above.
- The copies in `data/openfootball/` are exactly what we downloaded, so the
  simulation stays reproducible even if the upstream files change later.

We also downloaded lower-division files and part of 2026-27 while checking
coverage. We didn't use them, because League One and League Two for 2025-26
were incomplete and 2026-27 only ran to September 2026, so they aren't in this
folder.

## Cross-check

The 2025-26 table rebuilt from these results — Arsenal champions with 85
points; West Ham, Burnley and Wolves relegated — matches the Premier League's
own summary of the season. Champions and relegated clubs for all 16 seasons
were rebuilt from the results and checked against the public record. None
disagreed.

## What we didn't use, and why

We looked at two other sources and turned both down, so no data from either of
them is in this repository or in the video. One had an API that no longer
responded and no clear commercial licence. The other offers its files free for
private and academic use only, and a monetised channel is commercial use. That
last point is why we build our own ratings from public-domain results instead
of borrowing somebody else's: it's slower, but it's ours to publish.
