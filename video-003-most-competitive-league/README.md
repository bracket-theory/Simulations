# Which league is actually the most competitive?

Europe's big five leagues, twelve seasons each, 21,588 matches, and five
different tests of what "competitive" means. The Premier League wins with 17.5
points and Ligue 1 scores 17 — and if you weight matchdays over trophies,
France wins the whole thing. This folder contains everything behind that video.

## Run it yourself

You need Python 3 and NumPy.

```bash
python3 analysis.py
```

It takes a few seconds, including the 40,000 simulated seasons of identical
clubs that calibrate the table-spread test. Seeds are fixed, so you'll get
exactly the numbers in the video.

The interesting knob is `WEIGHTS` near the bottom. The video reports equal
weight, title-first, matchday-first and no-title, because a single index that
hides its weights isn't a measurement. Put your own definition in and see where
it lands.

## What's in here

| File | What it is |
|---|---|
| `analysis.py` | The whole thing: tables, the identical-clubs simulation, per-league Elo, the five tests and the index |
| `parameters.json` | Every parameter, seed and weight |
| `results.json` | Every league, every season, every table, plus points and scores under all four weightings |
| `data/openfootball/` | The 61 source files we used, exactly as downloaded |
| `SOURCES.md` | Where the data came from, its licence, and the holes we had to declare |

## The five tests

1. **Who wins.** The effective number of champions — how many equally likely
   winners would produce this much concentration. Premier League 3.13,
   Bundesliga 1.18.
2. **Margin.** The average title margin, scaled to a 38-game season. Spain
   6.9 points, Germany 12.9.
3. **Spread.** How stretched the whole table is, divided by what pure luck
   produces in a league of that size. Germany is tightest, Italy widest.
4. **Churn.** New clubs in the top four each season. France 1.82, Spain 0.73.
5. **Upsets.** Our own Elo inside each league, 19,762 matches judged. The
   Bundesliga favourite loses 24.7% of the time, Serie A's only 20.2%.

Five points for first in each test, one for last, ties sharing the average.

## Honest limits

This doesn't measure which league is best. These clubs barely play each other,
so domestic results can't rank them across countries. Tables use points per
game, because Covid cut Ligue 1 2019-20 short, and points won on the pitch, so
Juventus's ten-point deduction in 2022-23 isn't applied — they're third in our
table and seventh in the official one. Rank points also ignore how big the gap
between two leagues is. That's a real weakness, and it's why the video shows
three alternative weightings instead of pretending the first one is truth.
