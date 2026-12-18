# Sources

Accessed 18 December 2026.

- **OpenFootball (football.json)** — every result in England, Spain, Germany,
  Italy and France from 2014-15 to 2025-26, the first window where all five
  leagues exist in the dataset. Licence: **CC0 1.0 Universal** (public domain,
  commercial use allowed), checked in the repository's `LICENSE.md`.
  https://github.com/openfootball/football.json
- **OpenFootball (italy)** — Serie A 2024-25 is missing the scores for its final
  round in the JSON, so those ten results come from `2024-25/1-seriea.txt` in
  the same project's Italy repository, saved alongside the JSON. Also CC0.
  https://github.com/openfootball/italy

We didn't use football-data.co.uk (private and academic use only, and a
monetised channel is commercial use), Club Elo (unclear commercial licence),
or any xG or player-level provider without a clean commercial licence.

Declared holes: Ligue 1 2019-20 stopped after 279 matches because of Covid and
one 2025-26 Ligue 1 match was cancelled, which is why everything uses points
per game. Spain's head-to-head tiebreak isn't modelled; no title in this window
turns on it.
