# 320 Premier League teams, one knockout bracket

Every Premier League team from the last 16 seasons — all 320 of them — in a
single knockout bracket, with a random draw every round and no seeding to
protect anyone. We ran the whole tournament 20,000 times before playing one
bracket properly. This folder contains everything behind that video.

## Run it yourself

You need Python 3 and nothing else. No packages to install.

```bash
python3 simulation.py
```

It takes about 15 seconds and rewrites `parameters.json`, `ratings.csv`,
`results.json` and `featured-bracket.json`. The seeds are fixed, so you'll get
exactly the numbers in the video: Manchester City 2018-19 rated 1,821.8 and
winning 7.425% of tournaments, 210 different winners across 20,000 runs, and a
featured bracket won by a team that finished third in real life.

If you think a parameter is wrong, change it in `PARAMS` at the top of
`simulation.py` and run it again. A higher K-factor, no regression between
seasons, a seeded draw — each one gives a different, defensible answer.

## What's in here

| File | What it is |
|---|---|
| `simulation.py` | The Elo model and the tournament, standard library only |
| `parameters.json` | Every parameter and seed the video used |
| `ratings.csv` | All 320 teams: Elo, league position, points, goals, and how often each one won or went deep |
| `results.json` | The full Monte Carlo summary and season-by-season history |
| `featured-bracket.json` | Every tie of the bracket we played in the video, with the win probability before each one |
| `data/openfootball/` | The 16 source files we used, exactly as downloaded |
| `SOURCES.md` | Where the data came from, its licence, and what we didn't use |

## The model, briefly

- **Ratings.** Our own Elo, updated match by match from 6,080 results across
  2010-11 to 2025-26. K = 20, home advantage = 60 Elo, a goal-difference
  multiplier, 25% regression toward 1500 between seasons, and new clubs enter
  at 1450. Each team keeps the rating it had on the final day of its season.
- **Tournament.** 320 isn't a power of two, so 64 preliminary ties cut the
  field to 256, then it's straight knockout. A random draw every round, like
  the FA Cup, at a neutral venue. The Elo gap sets each team's chance of
  advancing, so draws, extra time and penalties are folded into that chance
  rather than modelled separately.
- **Runs.** 20,000 tournaments (seed 3202026), plus one featured bracket whose
  seed (20261218, the production date) was fixed before we saw the result. We
  didn't go shopping for a prettier bracket.

## Honest limits

Elo only compares a team with its own contemporaries, so this assumes the
league itself stayed about as strong across 16 years. That's a real assumption
and we say it in the video. Points totals are rebuilt from results on the
pitch, so points deductions aren't applied — the Elo only ever sees results,
so the simulation isn't affected, but a couple of league positions in
`ratings.csv` won't match the official table.

## Licence

Code: MIT. Ratings and generated outputs: CC BY 4.0, credit Bracket Theory.
The OpenFootball results in `data/` are CC0 1.0 Universal (public domain),
from https://github.com/openfootball/football.json — thank you to the
OpenFootball contributors for keeping football data open.
