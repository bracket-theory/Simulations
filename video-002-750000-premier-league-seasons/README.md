# 15 Premier League seasons, replayed 50,000 times each

Restart a Premier League season in August, knowing only what we knew then.
Does history repeat itself? This folder contains everything behind that
Bracket Theory video: 15 real seasons, each replayed 50,000 times from
ratings frozen before its first match — 750,000 seasons in total. The August
favourite won only four of the fifteen titles, and three champions in three
straight years scored more points than they managed in any of their 50,000
replays.

## Run it yourself

You need Python 3, numpy and scipy. Video 001 ran on the standard library
alone, but 750,000 full seasons in pure Python would take hours, so this one
doesn't pretend otherwise.

```bash
pip install -r requirements.txt
python3 simulation.py
```

It takes about a minute and rewrites `parameters.json`, `ratings.csv`,
`results.json` and `facts.md`. The seeds are fixed, so with the pinned
library versions you'll get exactly the numbers in the video: the August
favourite winning 4 of 15 titles when their chances added up to about 7.4,
Leicester winning the league 8 times in 50,000 replays and never with more
than 76 points, and 72 of 300 team-seasons finishing outside the middle 90%
of their replays.

One reproducibility note worth stating plainly. Numpy allows its `Generator`
to change the random stream between versions, which is why
`requirements.txt` pins the versions that produced the video
(numpy 1.26.4, scipy 1.11.4, on Python 3.12). Newer versions should land
very close, because 50,000 replays is a lot of replays, but a count like
Leicester's eight could come out as six or ten. If you want the published
counts exactly, use the pins.

If you think a parameter is wrong, change it in `PARAMS` at the top of
`simulation.py` and run it again. A higher K-factor, no regression between
seasons, new clubs entering lower — each one gives a different, defensible
answer about what August knew.

## What's in here

| File | What it is |
|---|---|
| `simulation.py` | The frozen Elo, the Poisson goals model and the 750,000 replays |
| `requirements.txt` | The pinned numpy and scipy versions that produced the video |
| `parameters.json` | Every parameter and seed, including the fitted goals model |
| `ratings.csv` | All 300 frozen August ratings, with the real outcome and the simulated distribution beside each one |
| `results.json` | The full output: every team, every season, full points histograms |
| `facts.md` | The generated facts sheet every number in the script was checked against |
| `data/openfootball/` | The 16 source files we used, exactly as downloaded |
| `SOURCES.md` | Where the data came from, its licence, and what we didn't use |

The histograms in the video are drawn straight from the distributions in
`results.json`, so nothing on screen is smoothed or redrawn by hand. And if
a number in the video ever disagrees with `facts.md`, the video is wrong.
That file is always generated from the results, never typed by hand,
precisely so the script gets checked against the machine's numbers instead
of somebody's memory. The production copy was in Portuguese, because that's
the language we work in; the one here is the same generated sheet in English,
with two aggregates the video leans on spelled out instead of left to be
derived from the tables.

One more piece of housekeeping, since this folder asks you to check our work.
`simulation.py` is the production code rewritten to be read — proper names,
comments, the facts sheet folded into the same script. Before publishing it,
we ran the rewrite from scratch in an empty folder containing nothing but the
script and the source data, and its `results.json` and `parameters.json` came
out byte-for-byte identical to the files the video was actually rendered
from: 46,118 fields compared, no differences. The graphics read those
results directly, so the numbers on screen and the numbers here aren't two
runs that happen to agree. They're the same run.

## The model, briefly

- **Ratings.** Our own Elo, the same parameters as video 001, updated match
  by match from real results. K = 20, home advantage = 60 Elo, a
  goal-difference multiplier, 25% regression toward 1500 between seasons,
  and new clubs enter at 1450. The difference here is where we take the
  snapshot: before the first match of each season, so no result from that
  season can leak in. 2010-11 is burn-in only, and the 15 replayed seasons
  run from 2011-12 to 2025-26.
- **Matches.** The real fixture list, all 380 matches, with scorelines from
  independent Poisson distributions for home and away goals. The log of each
  expected-goals figure is linear in the Elo gap, fitted by maximum
  likelihood on 5,700 pre-match ratings. Equal teams expect about 1.48 goals
  at home and 1.20 away, and the simulated draw rate of 23.5–24.9% matches
  the real 23.9%, which is the sanity check we show on screen.
- **Runs.** 50,000 complete seasons each, one fixed seed per season (base
  seed 20261218, the production date, plus the season's index), with tables
  settled on points, goal difference, then goals scored.

## Honest limits

The model can't see transfers, managers or injuries, and team strength stays
frozen from August to May. That isn't an oversight we hope you won't notice —
it's the experiment. A model that updated ratings during the season would
forecast better and answer a different question. The expected consequence is
the video's central finding: because real teams change during a season, real
tables come out more stretched than simulated ones, and we measure that
drift rather than hide it.

A few smaller things, all declared in the video too. Points deductions aren't
simulated; the only ones in the replayed range are Everton's −8 and
Nottingham Forest's −4 in 2023-24, and they change neither the champion nor
the relegated clubs. Points in the video are on-pitch points, and every row
of `ratings.csv` carries the official total and position alongside, so you
can check that claim instead of trusting it. The 2011-12 ratings have only
one year of history behind them, which is why that race is the widest in the
set. The goals model knows the era's overall scoring rates, because it's
fitted on the whole period, even though it never sees a season's results
through the ratings. And independent Poissons ignore any correlation between
the two scorelines in the same match.

One last thing, because probabilities attract the wrong audience sometimes.
These are retrospective probabilities about seasons that have already
finished, produced by a model that deliberately refuses to learn during a
season. They aren't predictions, they aren't advice, and eight titles in
50,000 isn't a claim that Leicester couldn't win. It's a measurement of how
far a team has to travel from its August self.

## Licence

Code: MIT. Ratings and generated outputs: CC BY 4.0, credit Bracket Theory.
The OpenFootball results in `data/` are CC0 1.0 Universal (public domain),
from https://github.com/openfootball/football.json — thank you to the
OpenFootball contributors for keeping football data open.
