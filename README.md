# Bracket Theory

The code, parameters and ratings behind every Bracket Theory video.

The channel asks football questions that only exist because somebody did the
maths: knockout brackets with hundreds or thousands of teams, records
re-examined with the numbers on screen, ratings we build ourselves from real
results. The simulation *is* the video, so the simulation should be checkable.
That's what this repository is for.

Each video gets its own folder with the same shape:

- the simulation code, with its requirements stated plainly when it has any
  (video 001 runs on the Python standard library alone; video 002 needs
  numpy and scipy, because 750,000 full seasons is a different size of job;
  video 003 needs numpy);
- the exact parameters and random seeds the video used;
- the ratings it produced, as a CSV you can sort and argue with;
- the generated facts sheet the script was checked against, where the video
  has one;
- a snapshot of the source data, when the licence allows us to include it,
  plus a note on where the data came from and what we turned down.

Change a parameter, run the script again, and you'll get a different answer.
We'd rather you did that than take our word for it.

## Videos

- [`video-001-320-premier-league-teams/`](video-001-320-premier-league-teams/) —
  every Premier League team from 2010-11 to 2025-26 in one knockout bracket,
  with our own Elo ratings built from 6,080 results and the tournament run
  20,000 times.
- [`video-002-750000-premier-league-seasons/`](video-002-750000-premier-league-seasons/) —
  15 Premier League seasons replayed 50,000 times each from ratings frozen
  before the first match, so the gap between the replays and reality measures
  what August didn't know. Leicester win the league eight times in 50,000.
- [`video-003-most-competitive-league/`](video-003-most-competitive-league/) —
  Europe's big five leagues measured over twelve seasons each and 21,588
  matches, with five tests of what "competitive" means. The Premier League
  scores 17.5 points and Ligue 1 scores 17; weight matchdays over trophies
  and France wins the whole thing.

## How the videos are made

The narration is a synthetic voice, and we use AI tools to help write the
scripts and produce the graphics. We say so in every video and in the channel's
About section. The questions, the models, the parameters and the analysis are
ours, and every number on screen comes out of code like the code in here. We
don't use club crests, player photos or match footage: a club is a generic
colour and a three-letter code, because that's all a simulation needs.

## Licence

The code is MIT licensed, so use it, fork it, or strip it for parts. The
ratings and other outputs we generate are CC BY 4.0 — credit Bracket Theory
and they're yours. Source data keeps its own licence, which each folder states
plainly; the OpenFootball results in videos 001, 002 and 003 are CC0, public domain.
