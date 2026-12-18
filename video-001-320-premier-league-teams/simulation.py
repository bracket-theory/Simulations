"""320 Premier League team-seasons, one knockout bracket.

This is the code behind the Bracket Theory video of the same name. It builds
our own Elo ratings from 6,080 real Premier League results (2010-11 to
2025-26, OpenFootball, CC0), runs the full tournament 20,000 times, and then
plays one featured bracket with a seed that was fixed before we saw the
result.

Run it with nothing but the Python standard library:

    python3 simulation.py

It rewrites parameters.json, ratings.csv, results.json and
featured-bracket.json in this folder. The seeds are fixed, so you should get
exactly the numbers in the video. If you change a parameter in PARAMS below
and run it again, you'll get a different answer - which is rather the point.
"""

import collections
import csv
import json
import os
import random
import re
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "data", "openfootball")

PARAMS = dict(
    k=20,                  # Elo K-factor
    home_adv=60,           # home advantage, in Elo points
    new_club=1450,         # rating a club enters with after the first season
    start=1500,            # rating everyone starts on in 2010-11
    regression=0.25,       # 25% regression toward 1500 between seasons
    sims=20000,
    seed_montecarlo=3202026,
    seed_featured=20261218,   # the production date, fixed in advance
    seasons=[f"{y}-{str(y + 1)[2:]}" for y in range(2010, 2026)],
    note="Elo expectation = probability of advancing; neutral venue; "
         "random draw every round",
)


def canon(name):
    """Short, consistent club names. OpenFootball spellings vary by season."""
    name = re.sub(r"\s+FC$", "", name.strip())
    name = re.sub(r"^AFC ", "", name)
    return {
        "Brighton & Hove Albion": "Brighton", "Tottenham Hotspur": "Tottenham",
        "Wolverhampton Wanderers": "Wolves", "West Ham United": "West Ham",
        "Newcastle United": "Newcastle", "Manchester United": "Man United",
        "Manchester City": "Man City", "Nottingham Forest": "Nott'm Forest",
        "Leeds United": "Leeds", "Norwich City": "Norwich",
        "Leicester City": "Leicester", "Stoke City": "Stoke",
        "Hull City": "Hull", "Cardiff City": "Cardiff",
        "Swansea City": "Swansea", "Birmingham City": "Birmingham",
        "Huddersfield Town": "Huddersfield", "Ipswich Town": "Ipswich",
        "Luton Town": "Luton", "West Bromwich Albion": "West Brom",
        "Queens Park Rangers": "QPR", "Sheffield United": "Sheffield Utd",
        "Wigan Athletic": "Wigan", "Blackburn Rovers": "Blackburn",
    }.get(name, name)


def build_ratings():
    """Elo updated match by match. Each team keeps its final-day rating."""
    elo, teams, history, total_matches = {}, [], [], 0
    for si, season in enumerate(PARAMS["seasons"]):
        with open(os.path.join(RAW, f"{season}_en1.json")) as f:
            matches = [m for m in json.load(f)["matches"] if m.get("score")]
        matches.sort(key=lambda m: (m.get("date", ""), m["team1"]))
        assert len(matches) == 380, (season, len(matches))

        present = sorted({canon(m["team1"]) for m in matches}
                         | {canon(m["team2"]) for m in matches})
        for t in present:
            if t not in elo:
                elo[t] = PARAMS["start"] if si == 0 else PARAMS["new_club"]
        table = {t: dict(pts=0, w=0, d=0, l=0, gf=0, ga=0) for t in present}

        for m in matches:
            total_matches += 1
            a, b = canon(m["team1"]), canon(m["team2"])
            score = m["score"]
            ga, gb = score["ft"] if isinstance(score, dict) else score
            expected_a = 1 / (1 + 10 ** (-(elo[a] + PARAMS["home_adv"] - elo[b]) / 400))
            actual_a = 1 if ga > gb else .5 if ga == gb else 0
            gd = abs(ga - gb)
            multiplier = 1 if gd <= 1 else 1.5 if gd == 2 else (11 + gd) / 8
            delta = PARAMS["k"] * multiplier * (actual_a - expected_a)
            elo[a] += delta
            elo[b] -= delta
            for t, gf, gg in ((a, ga, gb), (b, gb, ga)):
                x = table[t]
                x["gf"] += gf; x["ga"] += gg
                x["pts"] += 3 if gf > gg else 1 if gf == gg else 0
                x["w" if gf > gg else "d" if gf == gg else "l"] += 1

        # Points are rebuilt from results on the pitch, so deductions aren't
        # applied. The Elo only ever sees results, so it isn't affected.
        order = sorted(present, key=lambda t: (-table[t]["pts"],
                                               -(table[t]["gf"] - table[t]["ga"]),
                                               -table[t]["gf"]))
        for pos, t in enumerate(order, 1):
            teams.append(dict(club=t, season=season, elo=round(elo[t], 1),
                              pos=pos, **table[t],
                              gd=table[t]["gf"] - table[t]["ga"],
                              id=f"{t} {season}"))
        history.append(dict(season=season, champion=order[0],
                            champion_pts=table[order[0]]["pts"],
                            relegated=order[-3:]))
        for t in elo:
            elo[t] += (1500 - elo[t]) * PARAMS["regression"]

    teams.sort(key=lambda x: -x["elo"])
    for i, t in enumerate(teams, 1):
        t["seed"] = i
    return teams, history, total_matches


def play_tournament(teams, rng, record=False):
    """One single-elimination tournament.

    A random draw every round, like the FA Cup, at a neutral venue. The Elo
    gap sets each team's chance of advancing, so extra time and penalties are
    folded into that chance rather than modelled separately. 320 isn't a
    power of two, so 64 preliminary ties (128 teams, chosen at random) cut
    the field to 256 and it's straight knockout from there.
    """
    alive = list(range(len(teams)))
    rng.shuffle(alive)
    rounds, upsets, depth = [], [], {}
    while len(alive) > 1:
        n = len(alive)
        for x in alive:
            depth[x] = n
        target = 1 << ((n - 1).bit_length() - 1) if n & (n - 1) else n // 2
        ties = n - target
        players, byes = alive[:2 * ties], alive[2 * ties:]
        winners, results = [], []
        for i in range(0, len(players), 2):
            a, b = players[i], players[i + 1]
            p_a = 1 / (1 + 10 ** (-(teams[a]["elo"] - teams[b]["elo"]) / 400))
            w = a if rng.random() < p_a else b
            l = b if w == a else a
            winners.append(w)
            if teams[w]["elo"] < teams[l]["elo"]:
                upsets.append((teams[l]["elo"] - teams[w]["elo"], w, l, n))
            if record:
                results.append(dict(a=teams[a]["id"], b=teams[b]["id"],
                                    w=teams[w]["id"], p_a=round(p_a, 3)))
        if record:
            rounds.append(dict(alive_before=n, ties=ties, byes=len(byes),
                               results=results,
                               survivors=[teams[x]["id"] for x in winners + byes]))
        alive = winners + byes
        rng.shuffle(alive)
    depth[alive[0]] = 1
    return alive[0], depth, rounds, upsets


def main():
    teams, history, total_matches = build_ratings()
    print(f"{total_matches} matches, {len(teams)} team-seasons, "
          f"{len({t['club'] for t in teams})} clubs")

    rng = random.Random(PARAMS["seed_montecarlo"])
    wins = collections.Counter()
    reach = {k: collections.Counter() for k in (16, 8, 4, 2)}
    champion_seeds, deepest_relegated = [], []
    title_winners_win = top10_win = 0
    relegated = [i for i, t in enumerate(teams) if t["pos"] >= 18]

    for _ in range(PARAMS["sims"]):
        champion, depth, _, _ = play_tournament(teams, rng)
        wins[champion] += 1
        champion_seeds.append(teams[champion]["seed"])
        if teams[champion]["pos"] == 1:
            title_winners_win += 1
        if teams[champion]["seed"] <= 10:
            top10_win += 1
        deepest_relegated.append(min(depth[i] for i in relegated))
        for k in reach:
            for i, d in depth.items():
                if d <= k:
                    reach[k][i] += 1

    for i, t in enumerate(teams):
        t["win_pct"] = round(100 * wins[i] / PARAMS["sims"], 3)
        t["wins"] = wins[i]
        for k in reach:
            t[f"reach_{k}_pct"] = round(100 * reach[k][i] / PARAMS["sims"], 2)

    summary = dict(
        sims=PARAMS["sims"],
        champion_seed_median=statistics.median(champion_seeds),
        champion_seed_p90=sorted(champion_seeds)[int(.9 * len(champion_seeds))],
        worst_champion_seed=max(champion_seeds),
        distinct_winners=len(wins),
        pct_title_winner=round(100 * title_winners_win / PARAMS["sims"], 2),
        pct_top10_seed=round(100 * top10_win / PARAMS["sims"], 2),
        relegated_reach16_pct=round(100 * sum(1 for d in deepest_relegated if d <= 16) / PARAMS["sims"], 2),
        relegated_reach4_pct=round(100 * sum(1 for d in deepest_relegated if d <= 4) / PARAMS["sims"], 2),
        relegated_best_ever=min(deepest_relegated),
        seed_hist={str(k): sum(1 for s in champion_seeds if lo < s <= k)
                   for lo, k in [(0, 10), (10, 20), (20, 40), (40, 80),
                                 (80, 160), (160, 320)]},
    )

    # The one bracket we play properly in the video. The seed is the
    # production date. We didn't go shopping for a prettier bracket.
    frng = random.Random(PARAMS["seed_featured"])
    champion, _, rounds, upsets = play_tournament(teams, frng, record=True)
    upsets.sort(reverse=True)
    featured = dict(
        champion=teams[champion]["id"],
        rounds=rounds,
        biggest_upsets=[dict(gap=round(g, 1), winner=teams[w]["id"],
                             loser=teams[l]["id"], alive_before=n)
                        for g, w, l, n in upsets[:12]],
    )

    def dump(name, obj):
        with open(os.path.join(HERE, name), "w") as f:
            json.dump(obj, f, indent=1, ensure_ascii=False)

    dump("parameters.json", PARAMS)
    dump("results.json", dict(params=PARAMS, total_matches=total_matches,
                              clubs=sorted({t["club"] for t in teams}),
                              history=history, teams=teams,
                              monte_carlo=summary))
    dump("featured-bracket.json", featured)

    fields = ["seed", "club", "season", "elo", "pos", "pts", "w", "d", "l",
              "gf", "ga", "gd", "wins", "win_pct", "reach_16_pct",
              "reach_8_pct", "reach_4_pct", "reach_2_pct"]
    with open(os.path.join(HERE, "ratings.csv"), "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(teams)

    print(f"\nStrongest of the 320: {teams[0]['id']} "
          f"({teams[0]['elo']} Elo, wins {teams[0]['win_pct']}% of tournaments)")
    print(f"Weakest: {teams[-1]['id']} ({teams[-1]['elo']} Elo)")
    print(f"Distinct winners in {PARAMS['sims']:,} runs: {summary['distinct_winners']}")
    print(f"Featured bracket champion: {featured['champion']}")


if __name__ == "__main__":
    main()
