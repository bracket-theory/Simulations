# Sources — video 002

Accessed 18 December 2026. These are the same files video 001 used; nothing
new was downloaded for this video, and no new data source entered the model.

## What we used

**OpenFootball (football.json)** — Premier League results, 2010-11 to
2025-26. Sixteen `en.1.json` files, 380 matches each, 6,080 in total.
2010-11 serves only as burn-in for the ratings; the 15 replayed seasons are
2011-12 to 2025-26.

- Repository: https://github.com/openfootball/football.json
- File pattern: `https://raw.githubusercontent.com/openfootball/football.json/master/<season>/en.1.json`
- Licence: **CC0 1.0 Universal** (public domain, commercial use allowed),
  checked in the repository's `LICENSE.md` during video 001's production.
- The copies in `data/openfootball/` are exactly what we downloaded, so the
  simulation stays reproducible even if the upstream files change later.
  They're byte-for-byte the same files as the ones in video 001's folder.
  We duplicate them here on purpose, so this folder runs on its own if you
  download nothing else.

Everything else in this folder is ours: the Elo ratings, the fitted goals
model, the replays and the facts sheet. No rating, probability or parameter
was borrowed from anyone.

## Cross-check

Champions, relegated clubs and points rebuilt from these results match the
public record of the seasons. The 2025-26 table — Arsenal champions with 85
points; West Ham, Burnley and Wolves relegated — matches the Premier
League's own summary of the season:
https://www.premierleague.com/en/news/4668605/everything-thats-been-decided-in-202526-premier-league

Points deductions needed a separate check, because a table rebuilt from
results can't see them. The only deductions in the replayed range are
Everton's −8 and Nottingham Forest's −4 in 2023-24, both for breaches of the
league's profitability rules. Everton's original ten points became six on
appeal, with two more deducted in April 2024; Forest lost four in March
2024. Neither deduction changes the champion or the relegated clubs that
season, which is easy to verify here: `results.json` and `ratings.csv` store
on-pitch and official points and positions side by side, and the bottom three
are Luton, Burnley and Sheffield Utd either way. The deductions aren't
simulated, and the video says its points are on-pitch points.

## What we didn't use, and why

The same two sources we turned down for video 001 stayed turned down, so no
data from either of them is in this repository or in the video. One had an
API that no longer responded and no clear commercial licence. The other
offers its files free for private and academic use only, and a monetised
channel is commercial use.

That constraint matters more for this video than it did for the last one.
Frozen August ratings are exactly the kind of thing you'd be tempted to
borrow from an established ratings site, and the video would have been
quicker to make that way. We built our own from public-domain results
instead, with the parameters published in this folder, because a rating we
can't show the working for isn't one we can ask you to argue with.
