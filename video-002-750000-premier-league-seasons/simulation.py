"""750,000 Premier League seasons: 15 real seasons, each replayed 50,000 times.

This is the code behind the Bracket Theory video "I Replayed 15 Premier
League Seasons 50,000 Times Each". The rule that makes the experiment honest
is simple: for every season, the code freezes each team's Elo rating before
the first match of that season, then replays the real fixture list with
simulated scorelines. Nothing from the season itself can leak into the
ratings, so the gap between the replays and reality measures what August
didn't know - mostly transformation.

Run it from this folder:

    pip install -r requirements.txt
    python3 simulation.py

Unlike video 001, this one needs numpy and scipy, because 750,000 full
seasons in pure Python would take hours. It rewrites parameters.json,
ratings.csv, results.json and facts.md in this folder. The seeds are fixed,
so with the pinned library versions you should get exactly the numbers in
the video, Leicester's eight titles in 50,000 included. If you think a
parameter in PARAMS below is wrong, change it and run the script again.
You'll get a different, defensible answer, which is rather the point.
"""

import csv
import json
import os
import re
import statistics
import time

import numpy as np
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "data", "openfootball")

PARAMS = dict(
    k=20,                  # Elo K-factor
    home_adv=60,           # home advantage, in Elo points
    new_club=1450,         # rating a club enters with after the first season
    start=1500,            # rating everyone starts on in 2010-11
    regression=0.25,       # 25% regression toward 1500 between seasons
    sims_per_season=50000,
    chunk=10000,           # replays per batch, so memory stays modest
    seed=20261218,         # base seed (the production date); season i uses seed + i
    burn_in="2010-11",     # history for the ratings, never replayed itself
    seasons=[f"{y}-{str(y + 1)[2:]}" for y in range(2010, 2026)],
    # The only official deductions in the replayed range. They aren't
    # simulated, and they change neither the champion nor the relegated
    # clubs, but we record them so the outputs can show on-pitch and
    # official points side by side instead of quietly mixing the two.
    deductions={"2023-24": {"Everton": 8, "Nott'm Forest": 4}},
    note="Frozen opening-day Elo; real fixture list; independent Poisson goals; "
         "ties on points, goal difference, goals scored",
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


def full_time(match):
    score = match["score"]
    return score["ft"] if isinstance(score, dict) else score


def build_history():
    """Walk through 16 seasons of real results, once, in order.

    The Elo updates match by match, exactly as in video 001, but here the
    important snapshot is at the other end of the season: we record each
    team's rating before the first match is played, and that frozen number
    is all the replays are ever allowed to see. 2010-11 exists only to give
    the ratings a year of history, which is why 2011-12 is the widest race
    in the set and the video says so.

    The walk also collects the real fixture list, the real final table, and
    every pre-match rating from 2011-12 onward. The goals model is fitted
    on those pre-match ratings later, so the model does know the era's
    overall scoring rates even though it doesn't know any season's results
    through its ratings.
    """
    elo = {}
    opening = {}    # season -> {team: Elo frozen before its first match}
    fixtures = {}   # season -> [(home, away)] in the order they were played
    actual = {}     # season -> real table, in official order
    prematch = []   # (Elo gap incl. home advantage, home goals, away goals)

    for si, season in enumerate(PARAMS["seasons"]):
        with open(os.path.join(RAW, f"{season}_en1.json")) as f:
            matches = [m for m in json.load(f)["matches"] if m.get("score")]
        matches.sort(key=lambda m: (m.get("date", ""), m["team1"]))
        assert len(matches) == 380, (season, len(matches))

        present = sorted({canon(m["team1"]) for m in matches}
                         | {canon(m["team2"]) for m in matches})
        assert len(present) == 20
        for t in present:
            if t not in elo:
                elo[t] = PARAMS["start"] if si == 0 else PARAMS["new_club"]

        # Freeze here, before a single result from this season is read.
        opening[season] = {t: round(elo[t], 1) for t in present}
        fixtures[season] = [(canon(m["team1"]), canon(m["team2"]))
                            for m in matches]

        table = {t: dict(w=0, d=0, l=0, gf=0, ga=0) for t in present}
        for m in matches:
            a, b = canon(m["team1"]), canon(m["team2"])
            ga, gb = full_time(m)
            if si:
                prematch.append((elo[a] + PARAMS["home_adv"] - elo[b], ga, gb))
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
                x["w" if gf > gg else "d" if gf == gg else "l"] += 1

        # Points in the video are on-pitch points (3/1/0 from results). The
        # official total and position ride along in every row, so a reader
        # can check the two 2023-24 deductions without trusting us.
        deductions = PARAMS["deductions"].get(season, {})
        rows = []
        for t, x in table.items():
            onpitch = 3 * x["w"] + x["d"]
            rows.append(dict(team=t, pts=onpitch,
                             official_pts=onpitch - deductions.get(t, 0),
                             gd=x["gf"] - x["ga"], **x))
        rows.sort(key=lambda r: (-r["pts"], -r["gd"], -r["gf"], r["team"]))
        for i, r in enumerate(rows, 1):
            r["pos_onpitch"] = i
        official = sorted(rows, key=lambda r: (-r["official_pts"], -r["gd"],
                                                -r["gf"], r["team"]))
        for i, r in enumerate(official, 1):
            r["pos"] = i
        actual[season] = sorted(rows, key=lambda r: r["pos"])

        for t in elo:
            elo[t] += (1500 - elo[t]) * PARAMS["regression"]

    return opening, fixtures, actual, prematch


def fit_goals_model(prematch):
    """Independent Poisson goals for home and away, fitted by likelihood.

    The log of each expected-goals figure is linear in the Elo gap, home
    advantage included:

        lambda_home = exp(ah + b * gap / 100)
        lambda_away = exp(aa - b * gap / 100)

    One slope serves both sides, so a stronger team scores more and concedes
    less by the same factor. The fit uses 5,700 pre-match ratings (2011-12
    onward) and the goals that actually followed them. Equal teams come out
    at about 1.48 expected goals at home and 1.20 away, and the simulated
    draw rate lands on the real one, which is the sanity check we show.

    Independent Poissons ignore any correlation between the two scorelines
    in the same match. That's a real simplification, and it's declared in
    the video rather than hidden.
    """
    pre = np.array(prematch, float)
    x = pre[:, 0] / 100
    gh, ga = pre[:, 1], pre[:, 2]

    def negative_log_likelihood(p):
        lh = np.exp(p[0] + p[2] * x)
        la = np.exp(p[1] - p[2] * x)
        return np.sum(lh - gh * np.log(lh)) + np.sum(la - ga * np.log(la))

    fit = minimize(negative_log_likelihood, [0.3, 0.1, 0.2],
                   method="Nelder-Mead",
                   options=dict(xatol=1e-8, fatol=1e-8, maxiter=4000))
    ah, aa, b = [float(v) for v in fit.x]
    PARAMS["goals_model"] = dict(
        form="lambda_home=exp(ah+b*(elo_home+60-elo_away)/100); "
             "lambda_away=exp(aa-b*(...)/100)",
        ah=round(ah, 5), aa=round(aa, 5), b=round(b, 5),
        fitted_on=f"{len(pre)} pre-match ratings, 2011-12..2025-26",
        actual_home_goals=round(float(gh.mean()), 3),
        actual_away_goals=round(float(ga.mean()), 3),
        actual_draw_rate=round(float((gh == ga).mean()), 4),
        equal_teams_home_lambda=round(float(np.exp(ah + b * .6)), 3),
        equal_teams_away_lambda=round(float(np.exp(aa - b * .6)), 3),
    )
    return ah, aa, b


def replay_season(season_index, season, opening, fixtures, actual, goals):
    """Replay one season 50,000 times from its frozen August ratings.

    The fixture list is the real one, all 380 matches, and each replay
    builds a full table with the league's tiebreakers: points, then goal
    difference, then goals scored. Team strength never moves between August
    and May. A model that updated ratings during the season would forecast
    better and answer a different question, so the frozen strength is the
    experiment, not an oversight.

    Replays run in batches of 10,000. The random draws come from one seeded
    generator per season, home goals first and then away goals in every
    batch, and that order matters: it's what makes the published counts
    reproducible instead of merely similar.
    """
    ah, aa, b = goals
    n_sims = PARAMS["sims_per_season"]
    teams = sorted(opening[season])
    idx = {t: i for i, t in enumerate(teams)}
    fx = fixtures[season]
    home_idx = np.array([idx[a] for a, _ in fx])
    away_idx = np.array([idx[b_] for _, b_ in fx])
    gap = np.array([(opening[season][a] + PARAMS["home_adv"]
                     - opening[season][b_]) / 100 for a, b_ in fx])
    lambda_home = np.exp(ah + b * gap)
    lambda_away = np.exp(aa - b * gap)
    rng = np.random.default_rng(PARAMS["seed"] + season_index)

    champ = np.zeros(20, int)
    top4 = np.zeros(20, int)
    top5 = np.zeros(20, int)
    relegated = np.zeros(20, int)
    pts_all = np.zeros((n_sims, 20), np.int16)  # every team's points, every replay
    pos_sum = np.zeros(20, float)
    champ_pts, margin, pts_17th, pts_18th = [], [], [], []
    draws = goals_total = 0

    done = 0
    while done < n_sims:
        n = min(PARAMS["chunk"], n_sims - done)
        home_goals = rng.poisson(lambda_home, size=(n, 380))
        away_goals = rng.poisson(lambda_away, size=(n, 380))
        draws += int((home_goals == away_goals).sum())
        goals_total += int(home_goals.sum() + away_goals.sum())

        # Collapse 380 scorelines into a table. Each team plays 19 of the
        # matches at home and 19 away, so a boolean mask per team picks out
        # its matches and the sums do the rest.
        pts = np.zeros((n, 20), int)
        gd = np.zeros((n, 20), int)
        gf = np.zeros((n, 20), int)
        home_pts = (home_goals > away_goals) * 3 + (home_goals == away_goals)
        away_pts = (away_goals > home_goals) * 3 + (home_goals == away_goals)
        for j in range(20):
            at_home = home_idx == j
            away = away_idx == j
            pts[:, j] = home_pts[:, at_home].sum(1) + away_pts[:, away].sum(1)
            gf[:, j] = home_goals[:, at_home].sum(1) + away_goals[:, away].sum(1)
            gd[:, j] = ((home_goals - away_goals)[:, at_home].sum(1)
                        + (away_goals - home_goals)[:, away].sum(1))

        # One sortable key per team: points dominate, goal difference
        # (shifted positive) breaks the first tie, goals scored the second.
        order = np.argsort(-(pts * 100000 + (gd + 300) * 200 + gf), axis=1)
        champ += np.bincount(order[:, 0], minlength=20)
        for k in range(4):
            top4 += np.bincount(order[:, k], minlength=20)
        for k in range(5):
            top5 += np.bincount(order[:, k], minlength=20)
        for k in range(17, 20):
            relegated += np.bincount(order[:, k], minlength=20)
        for k in range(20):
            pos_sum += np.bincount(order[:, k], minlength=20) * (k + 1)

        sorted_pts = np.sort(pts, axis=1)
        champ_pts.append(sorted_pts[:, -1])
        margin.append(sorted_pts[:, -1] - sorted_pts[:, -2])
        pts_17th.append(sorted_pts[:, 3])
        pts_18th.append(sorted_pts[:, 2])
        pts_all[done:done + n] = pts
        done += n

    champ_pts = np.concatenate(champ_pts)
    margin = np.concatenate(margin)
    pts_17th = np.concatenate(pts_17th)
    pts_18th = np.concatenate(pts_18th)

    act = {r["team"]: r for r in actual[season]}
    elo_rank = {t: i + 1 for i, t in enumerate(
        sorted(teams, key=lambda t: -opening[season][t]))}
    team_rows = {}
    for t in teams:
        j = idx[t]
        pa = pts_all[:, j]
        team_rows[t] = dict(
            opening_elo=opening[season][t], elo_rank=elo_rank[t], actual=act[t],
            champ_count=int(champ[j]), champ_pct=round(float(champ[j] / n_sims * 100), 3),
            top4_pct=round(float(top4[j] / n_sims * 100), 2),
            top5_pct=round(float(top5[j] / n_sims * 100), 2),
            rel_count=int(relegated[j]), rel_pct=round(float(relegated[j] / n_sims * 100), 2),
            exp_pts=round(float(pa.mean()), 2), sd_pts=round(float(pa.std()), 2),
            avg_pos=round(float(pos_sum[j] / n_sims), 2),
            pts_pctiles={str(q): int(np.percentile(pa, q))
                         for q in (5, 25, 50, 75, 95)},
            p_pts_ge_actual=round(float((pa >= act[t]["pts"]).mean() * 100), 3),
            p_pts_le_actual=round(float((pa <= act[t]["pts"]).mean() * 100), 3),
            max_pts=int(pa.max()), min_pts=int(pa.min()),
            # The full points distribution. The histograms in the video are
            # drawn straight from this, so nothing on screen is smoothed.
            hist=[int(v) for v in np.bincount(pa, minlength=115)],
        )

    champion = actual[season][0]["team"]
    return dict(
        teams=team_rows,
        actual_order=[r["team"] for r in actual[season]],
        champion=champion,
        relegated=[r["team"] for r in actual[season][-3:]],
        favourite=max(teams, key=lambda t: team_rows[t]["champ_count"]),
        distinct_champions=int((champ > 0).sum()),
        champ_pts_median=float(np.median(champ_pts)),
        champ_pts_hist=[int(v) for v in np.bincount(champ_pts, minlength=115)],
        p_champ_ge_90=round(float((champ_pts >= 90).mean() * 100), 2),
        p_champ_ge_100=round(float((champ_pts >= 100).mean() * 100), 3),
        margin_median=float(np.median(margin)),
        p_margin_0=round(float((margin == 0).mean() * 100), 2),
        p18_median=float(np.median(pts_18th)),
        p17_median=float(np.median(pts_17th)),
        p_18th_ge_40=round(float((pts_18th >= 40).mean() * 100), 2),
        p_17th_le_35=round(float((pts_17th <= 35).mean() * 100), 2),
        sim_draw_rate=round(draws / (n_sims * 380), 4),
        sim_goals_per_match=round(goals_total / (n_sims * 380), 3),
    )


def write_ratings_csv(seasons):
    """The 300 frozen August ratings, with what actually happened beside them.

    One row per team-season, sorted by season and then by August Elo, so the
    file reads the way August saw each race. The simulated columns come from
    the same 50,000 replays as everything else in this folder.
    """
    fields = ["season", "club", "opening_elo", "elo_rank",
              "actual_pos", "actual_pos_on_pitch", "actual_pts",
              "official_pts", "w", "d", "l", "gf", "ga", "gd",
              "expected_pts", "sd_pts", "avg_pos",
              "champ_count", "champ_pct", "top4_pct", "top5_pct",
              "relegation_count", "relegation_pct",
              "pts_p5", "pts_p25", "pts_p50", "pts_p75", "pts_p95",
              "min_pts", "max_pts", "p_pts_ge_actual", "p_pts_le_actual"]
    rows = []
    for season, v in seasons.items():
        for club, x in sorted(v["teams"].items(),
                              key=lambda kv: kv[1]["elo_rank"]):
            a = x["actual"]
            rows.append(dict(
                season=season, club=club, opening_elo=x["opening_elo"],
                elo_rank=x["elo_rank"], actual_pos=a["pos"],
                actual_pos_on_pitch=a["pos_onpitch"], actual_pts=a["pts"],
                official_pts=a["official_pts"], w=a["w"], d=a["d"], l=a["l"],
                gf=a["gf"], ga=a["ga"], gd=a["gd"],
                expected_pts=x["exp_pts"], sd_pts=x["sd_pts"],
                avg_pos=x["avg_pos"], champ_count=x["champ_count"],
                champ_pct=x["champ_pct"], top4_pct=x["top4_pct"],
                top5_pct=x["top5_pct"], relegation_count=x["rel_count"],
                relegation_pct=x["rel_pct"],
                pts_p5=x["pts_pctiles"]["5"], pts_p25=x["pts_pctiles"]["25"],
                pts_p50=x["pts_pctiles"]["50"], pts_p75=x["pts_pctiles"]["75"],
                pts_p95=x["pts_pctiles"]["95"], min_pts=x["min_pts"],
                max_pts=x["max_pts"], p_pts_ge_actual=x["p_pts_ge_actual"],
                p_pts_le_actual=x["p_pts_le_actual"],
            ))
    with open(os.path.join(HERE, "ratings.csv"), "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def write_facts(seasons):
    """facts.md: the sheet every number in the script was checked against.

    Generated, never typed by hand, in production and here alike. If a
    number in the video disagrees with this file, the video is wrong.
    """
    p = PARAMS
    g = p["goals_model"]
    lines = [
        "# Generated facts — video 002 (don't edit by hand; run simulation.py)\n",
        f"50,000 replays x 15 seasons = 750,000. Base seed {p['seed']}, "
        f"season i uses seed + i. Goals model: ah={g['ah']} aa={g['aa']} "
        f"b={g['b']}, so equal teams expect {g['equal_teams_home_lambda']} "
        f"goals at home and {g['equal_teams_away_lambda']} away. Real draw "
        f"rate {g['actual_draw_rate'] * 100:.1f}%; simulated "
        f"{min(v['sim_draw_rate'] for v in seasons.values()) * 100:.1f}–"
        f"{max(v['sim_draw_rate'] for v in seasons.values()) * 100:.1f}% "
        f"per season. Points are on-pitch points; the two 2023-24 deductions "
        f"(Everton -8, Nott'm Forest -4) change neither the champion nor "
        f"the relegated clubs.\n",
        "## Season by season\n"
        "| Season | Real champion | Pts | August chance | Titles/50k | Favourite | Favourite's chance | Favourite finished | Median simulated champion pts | Real relegated clubs (chance) |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for s, v in seasons.items():
        c = v["teams"][v["champion"]]
        f = v["teams"][v["favourite"]]
        rel = ", ".join(f"{t} {v['teams'][t]['actual']['pts']}pts "
                        f"({v['teams'][t]['rel_pct']}%)" for t in v["relegated"])
        lines.append(
            f"| {s} | {v['champion']} | {c['actual']['pts']} | "
            f"{c['champ_pct']}% | {c['champ_count']} | {v['favourite']} | "
            f"{f['champ_pct']}% | {f['actual']['pos']} | "
            f"{v['champ_pts_median']:.0f} | {rel} |")

    rows = [(s, t, x) for s, v in seasons.items() for t, x in v["teams"].items()]
    above_max = [(s, t, x["actual"]["pts"], x["max_pts"])
                 for s, t, x in rows if x["p_pts_ge_actual"] == 0]
    below_min = [(s, t, x["actual"]["pts"], x["min_pts"])
                 for s, t, x in rows if x["actual"]["pts"] < x["min_pts"]]
    top_three = sum(
        sorted(v["teams"], key=lambda t: -v["teams"][t]["champ_count"])
        .index(v["champion"]) < 3 for v in seasons.values())
    worst_relegated = max((v["teams"][t]["actual"]["pts"], s, t)
                          for s, v in seasons.items() for t in v["relegated"])
    lines += [
        "\n## The aggregates the video leans on",
        f"- The August favourite won {sum(1 for v in seasons.values() if v['favourite'] == v['champion'])} "
        f"of 15 titles. Add up the favourites' chances and you'd expect "
        f"{sum(v['teams'][v['favourite']]['champ_pct'] for v in seasons.values()) / 100:.1f}.",
        f"- {top_three} of the 15 real champions were among the three "
        f"likeliest winners in August. The replays usually know the cast; "
        f"what they miss is the size of the season.",
        f"- The median simulated champion scores between "
        f"{min(v['champ_pts_median'] for v in seasons.values()):.0f} and "
        f"{max(v['champ_pts_median'] for v in seasons.values()):.0f} points, "
        f"depending on the season, and the real champion matched or beat "
        f"that median in "
        f"{sum(1 for v in seasons.values() if v['teams'][v['champion']]['actual']['pts'] >= v['champ_pts_median'])} "
        f"of 15 seasons.",
        f"- Team-seasons finishing outside the middle 90% of their replays: "
        f"{sum(1 for s, t, x in rows if x['actual']['pts'] < x['pts_pctiles']['5'] or x['actual']['pts'] > x['pts_pctiles']['95'])} "
        f"of 300. Luck alone would put about 30 there.",
        f"- Above the best of their 50,000 replays (season, team, real pts, "
        f"replay maximum): {above_max}. Below their replay minimum: "
        f"{below_min if below_min else 'none'}.",
        f"- Mean absolute error of expected points: "
        f"{statistics.mean([abs(x['actual']['pts'] - x['exp_pts']) for s, t, x in rows]):.1f} pts. "
        f"Typical spread inside the replays themselves, which is pure luck: "
        f"{statistics.mean([x['sd_pts'] for s, t, x in rows]):.1f}.",
        f"- In {statistics.mean([v['p_18th_ge_40'] for v in seasons.values()]):.1f}% "
        f"of simulated seasons, on average, the team in 18th had 40+ points. "
        f"In reality nobody went down with more than {worst_relegated[0]} "
        f"({worst_relegated[2]} {worst_relegated[1]}).",
        f"- Title decided on goal difference (level on points): "
        f"{statistics.mean([v['p_margin_0'] for v in seasons.values()]):.1f}% "
        f"of replays, on average.",
        f"- Real champions with 90+ points: "
        f"{sum(1 for v in seasons.values() if v['teams'][v['champion']]['actual']['pts'] >= 90)} "
        f"of 15. The highest simulated chance of a 90+ point champion in any "
        f"season: {max((v['p_champ_ge_90'], s) for s, v in seasons.items())}.",
        "\n## Biggest gaps (real points − expected points)",
    ]
    for s, t, x in sorted(rows, key=lambda r: -(r[2]["actual"]["pts"] - r[2]["exp_pts"]))[:10]:
        lines.append(
            f"- +{x['actual']['pts'] - x['exp_pts']:.1f} {t} {s}: "
            f"{x['actual']['pts']} real, {x['exp_pts']} expected, finished "
            f"{x['actual']['pos']}, August Elo #{x['elo_rank']} "
            f"({x['opening_elo']}), title {x['champ_pct']}%, top four "
            f"{x['top4_pct']}%, relegation {x['rel_pct']}%, best replay "
            f"{x['max_pts']}")
    for s, t, x in sorted(rows, key=lambda r: (r[2]["actual"]["pts"] - r[2]["exp_pts"]))[:10]:
        lines.append(
            f"- {x['actual']['pts'] - x['exp_pts']:.1f} {t} {s}: "
            f"{x['actual']['pts']} real, {x['exp_pts']} expected, finished "
            f"{x['actual']['pos']}, August Elo #{x['elo_rank']}, title "
            f"{x['champ_pct']}%, relegation {x['rel_pct']}%")

    lines.append("\n## Title chances, top six each season")
    for s, v in seasons.items():
        top = sorted(v["teams"].items(),
                     key=lambda kv: -kv[1]["champ_pct"])[:6]
        lines.append(f"- {s}: "
                     + ", ".join(f"{t} {x['champ_pct']}%" for t, x in top))

    lines.append("\n## Least likely relegations, and the escapes")
    rel_rows = [r for r in rows if r[1] in seasons[r[0]]["relegated"]]
    survivors = [r for r in rows if r[1] not in seasons[r[0]]["relegated"]]
    for s, t, x in sorted(rel_rows, key=lambda r: r[2]["rel_pct"])[:8]:
        lines.append(f"- Went down with a {x['rel_pct']}% chance: {t} {s}, "
                     f"{x['actual']['pts']} pts, {x['exp_pts']} expected, "
                     f"August Elo #{x['elo_rank']}")
    for s, t, x in sorted(survivors, key=lambda r: -r[2]["rel_pct"])[:8]:
        lines.append(f"- Survived with a {x['rel_pct']}% chance of going "
                     f"down: {t} {s}, finished {x['actual']['pos']}, "
                     f"{x['actual']['pts']} pts")

    with open(os.path.join(HERE, "facts.md"), "w") as f:
        f.write("\n".join(lines) + "\n")


def main():
    started = time.time()
    opening, fixtures, actual, prematch = build_history()
    goals = fit_goals_model(prematch)
    print("Goals model:", PARAMS["goals_model"])

    seasons = {}
    for si, season in enumerate(PARAMS["seasons"][1:], 1):
        result = replay_season(si, season, opening, fixtures, actual, goals)
        seasons[season] = result
        champion = result["teams"][result["champion"]]
        print(f"{season}: real champion {result['champion']} won "
              f"{champion['champ_count']:,} of 50,000 replays "
              f"({champion['champ_pct']}%), August favourite "
              f"{result['favourite']}  [{time.time() - started:.1f}s]")

    def dump(name, obj):
        with open(os.path.join(HERE, name), "w") as f:
            json.dump(obj, f, indent=1)

    dump("parameters.json", PARAMS)
    dump("results.json", dict(parameters=PARAMS, seasons=seasons))
    write_ratings_csv(seasons)
    write_facts(seasons)

    leicester = seasons["2015-16"]["teams"]["Leicester"]
    favourite_wins = sum(1 for v in seasons.values()
                         if v["favourite"] == v["champion"])
    print(f"\nThe August favourite won {favourite_wins} of 15 titles.")
    print(f"Leicester 2015-16: {leicester['champ_count']} titles in 50,000 "
          f"replays, best replay {leicester['max_pts']} points, "
          f"real team {leicester['actual']['pts']}.")
    print(f"750,000 seasons in {time.time() - started:.1f} seconds. Wrote "
          f"parameters.json, ratings.csv, results.json and facts.md.")


if __name__ == "__main__":
    main()
