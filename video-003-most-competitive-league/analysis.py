"""Video 003: which of Europe's big five leagues is actually the most
competitive? Twelve seasons (2014-15 to 2025-26), five leagues, five tests,
and a simulation of perfectly equal leagues as the calibration ruler.

Data: OpenFootball CC0 only. On-pitch points throughout (points deductions
such as Juventus 2022-23 or Everton 2023-24 are not applied: we are measuring
the football that was played, and the video says so). Serie A 2024-25 matchday
38 is missing from football.json, so those ten scores come from the
OpenFootball italy repository (also CC0), saved alongside the JSON. Ligue 1
2019-20 was curtailed by Covid and one 2025-26 Ligue 1 match was cancelled,
which is why every table metric uses points per game.

The index is deliberately simple and arguable: five tests, 5 points for first
down to 1 for last (tied leagues share the average). We also report how the
answer moves under title-first and matchday-first weights, because a single
number that hides its weights is not a measurement.
"""
import json, os, re, statistics as st, time
from collections import Counter, defaultdict
import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(BASE, "data", "openfootball")
ENRAW = RAW
LEAGUES = {"en": "Premier League", "es": "La Liga", "de": "Bundesliga",
           "it": "Serie A", "fr": "Ligue 1"}
SEASONS = [f"{y}-{str(y+1)[2:]}" for y in range(2014, 2026)]
P = dict(seasons=SEASONS, leagues=LEAGUES, seed=20261218, equal_sims=20000,
         elo=dict(k=20, home_adv=60, new_club=1450, start=1500, regression=0.25,
                  burn_in="2014-15 (upset rates start 2015-16)"),
         equal_league=dict(home_lambda=1.482, away_lambda=1.196,
                           note="video 002's fitted Poisson rates for equal teams; double round robin"),
         index="five tests, 5-1 rank points, ties share the average; equal weights, plus title-first and matchday-first sensitivity")

ALIAS = {
 "FC Bayern München":"Bayern","Bayern München":"Bayern","Bayer 04 Leverkusen":"Leverkusen",
 "Bayer Leverkusen":"Leverkusen","Bor. Mönchengladbach":"Gladbach","Borussia Mönchengladbach":"Gladbach",
 "Borussia Dortmund":"Dortmund","1899 Hoffenheim":"Hoffenheim","TSG 1899 Hoffenheim":"Hoffenheim",
 "SV Werder Bremen":"Werder","Werder Bremen":"Werder","FC Schalke 04":"Schalke","VfL Wolfsburg":"Wolfsburg",
 "VfB Stuttgart":"Stuttgart","Eintracht Frankfurt":"Frankfurt","1. FC Union Berlin":"Union Berlin",
 "Paris Saint-Germain":"PSG","Paris Saint-Germain FC":"PSG","AS Monaco":"Monaco","AS Monaco FC":"Monaco",
 "Lille OSC":"Lille","Olympique Lyonnais":"Lyon","Olympique Marseille":"Marseille",
 "Olympique de Marseille":"Marseille","RC Lens":"Lens","Racing Club de Lens":"Lens",
 "OGC Nice":"Nice","Stade Rennais":"Rennes","Stade Rennais FC 1901":"Rennes","Stade Brestois 29":"Brest",
 "FC Internazionale Milano":"Inter","Inter":"Inter","SSC Napoli":"Napoli","Juventus FC":"Juventus",
 "AC Milan":"Milan","AS Roma":"Roma","Lazio Roma":"Lazio","SS Lazio":"Lazio","Atalanta BC":"Atalanta",
 "ACF Fiorentina":"Fiorentina","Bologna FC 1909":"Bologna","Bologna FC":"Bologna","Como 1907":"Como",
 "FC Barcelona":"Barcelona","Real Madrid CF":"Real Madrid","Club Atlético de Madrid":"Atlético",
 "Atlético Madrid":"Atlético","Valencia CF":"Valencia","Villarreal CF":"Villarreal","Sevilla FC":"Sevilla",
 "Real Sociedad de Fútbol":"Real Sociedad","Athletic Club":"Athletic","Girona FC":"Girona",
 "Manchester City":"Man City","Manchester City FC":"Man City","Manchester United":"Man United",
 "Manchester United FC":"Man United","Liverpool FC":"Liverpool","Arsenal FC":"Arsenal",
 "Chelsea FC":"Chelsea","Leicester City":"Leicester","Tottenham Hotspur":"Tottenham",
 "Tottenham Hotspur FC":"Tottenham","Newcastle United":"Newcastle","Newcastle United FC":"Newcastle",
 "Aston Villa FC":"Aston Villa","Hellas Verona FC":"Hellas Verona","Parma FC":"Parma",
 "Parma Calcio 1913":"Parma","Sampdoria":"Sampdoria","UC Sampdoria":"Sampdoria",
 "Sassuolo Calcio":"Sassuolo","US Sassuolo Calcio":"Sassuolo","CD Alavés":"Alavés",
 "Deportivo Alavés":"Alavés","Espanyol Barcelona":"Espanyol","RCD Espanyol de Barcelona":"Espanyol",
 "RC Celta":"Celta","RC Celta de Vigo":"Celta","Rayo Vallecano de Madrid":"Rayo Vallecano",
 "Real Betis Balompié":"Real Betis","Real Valladolid CF":"Real Valladolid",
 "RC Strasbourg Alsace":"Strasbourg","RC Strasbourg":"Strasbourg"}
def canon(n):
    n = n.strip()
    if n in ALIAS: return ALIAS[n]
    n = re.sub(r"\s+(FC|CF|Calcio)$", "", n); n = re.sub(r"^AFC ", "", n)
    return ALIAS.get(n, {"Leicester City":"Leicester","Wolverhampton Wanderers":"Wolves",
        "Brighton & Hove Albion":"Brighton","West Ham United":"West Ham","Leeds United":"Leeds",
        "Norwich City":"Norwich","Nottingham Forest":"Nott'm Forest","Sheffield United":"Sheffield Utd",
        "Sunderland AFC":"Sunderland","Swansea City":"Swansea","West Bromwich Albion":"West Brom",
        "Hull City":"Hull","Cardiff City":"Cardiff","Stoke City":"Stoke"}.get(n, n))

def ft(m):
    s = m.get("score"); return s.get("ft") if isinstance(s, dict) else s

# Serie A 2024-25 matchday 38, from the OpenFootball italy text file (CC0)
def italy_patch():
    txt = open(os.path.join(RAW, "2024-25_it-seriea.txt")).read()
    tail = txt.split("Matchday 38")[1]
    out = []
    for line in tail.splitlines():
        line = re.sub(r"^\s*\d\d:\d\d\s+", "", line)
        m = re.search(r"^\s*(.+?)\s+v\s+(.+?)\s+(\d+)-(\d+)\s", line)
        if m: out.append((m.group(1).strip(), m.group(2).strip(), int(m.group(3)), int(m.group(4))))
    assert len(out) == 10, out
    return out

def load(s, l):
    path = os.path.join(ENRAW, f"{s}_en1.json") if l == "en" else os.path.join(RAW, f"{s}_{l}.1.json")
    ms = []
    for m in json.load(open(path))["matches"]:
        if ft(m): ms.append((m.get("date",""), canon(m["team1"]), canon(m["team2"]), ft(m)[0], ft(m)[1]))
    if (s, l) == ("2024-25", "it"):
        ms += [("2025-05-25", canon(a), canon(b), ga, gb) for a, b, ga, gb in italy_patch()]
    return sorted(ms)

def table(ms):
    tab = defaultdict(lambda: dict(gp=0, pts=0, gd=0, gf=0, w=0, d=0, l=0))
    for _, a, b, ga, gb in ms:
        for t, x, y in ((a, ga, gb), (b, gb, ga)):
            r = tab[t]; r["gp"] += 1; r["gd"] += x-y; r["gf"] += x
            r["pts"] += 3 if x > y else 1 if x == y else 0
            r["w" if x > y else "d" if x == y else "l"] += 1
    rows = [dict(team=t, ppg=round(r["pts"]/r["gp"], 4), **r) for t, r in tab.items()]
    # points per game first (curtailed France), then goal difference per game, goals.
    # Spain's head-to-head tiebreak is not modelled; no title or top-four place in
    # this window turns on it at equal points per game except where flagged in facts.
    rows.sort(key=lambda r: (-r["ppg"], -r["gd"]/r["gp"], -r["gf"], r["team"]))
    for i, r in enumerate(rows, 1): r["pos"] = i
    return rows

# ---------- calibration: perfectly equal leagues ----------
t0 = time.time(); rng = np.random.default_rng(P["seed"]); baseline = {}
for nteams in (18, 20):
    fx = [(a, b) for a in range(nteams) for b in range(nteams) if a != b]
    hi = np.array([a for a, _ in fx]); ai = np.array([b for _, b in fx]); N = P["equal_sims"]
    stds, gaps, ranges, champs, sorted_sum = [], [], [], [], None
    for chunk in range(0, N, 2000):
        n = min(2000, N-chunk)
        H = rng.poisson(1.482, size=(n, len(fx))); A = rng.poisson(1.196, size=(n, len(fx)))
        hw = (H > A)*3 + (H == A); aw = (A > H)*3 + (H == A); pts = np.zeros((n, nteams))
        for j in range(nteams): pts[:, j] = hw[:, hi == j].sum(1) + aw[:, ai == j].sum(1)
        ppg = np.sort(pts/(2*(nteams-1)), axis=1)[:, ::-1]
        sorted_sum = ppg.sum(0) if sorted_sum is None else sorted_sum+ppg.sum(0)
        stds.append(ppg.std(1)); gaps.append(ppg[:, 0]-ppg[:, 1])
        ranges.append(ppg[:, 0]-ppg[:, -1]); champs.append(ppg[:, 0])
    f = lambda v: round(float(np.concatenate(v).mean()), 4)
    baseline[str(nteams)] = dict(std=f(stds), gap=f(gaps), range=f(ranges), champ_ppg=f(champs), avg_sorted_ppg=[round(float(x),3) for x in sorted_sum/N])
print("equal-league baseline", baseline, round(time.time()-t0, 1), "s")

# ---------- real leagues ----------
out = {}
for l, name in LEAGUES.items():
    elo = {}; fav = up = draw = n = 0; brier = 0.0; upset_by_season = {}
    seasons = {}
    for si, s in enumerate(SEASONS):
        ms = load(s, l); rows = table(ms)
        for r in rows: elo.setdefault(r["team"], 1500 if si == 0 else 1450)
        sf = su = sd = 0
        for _, a, b, ga, gb in ms:
            elo.setdefault(a, 1450); elo.setdefault(b, 1450)
            ea = 1/(1+10**(-(elo[a]+60-elo[b])/400)); sa = 1 if ga > gb else .5 if ga == gb else 0
            if si > 0:
                n += 1; brier += (ea-sa)**2
                if ga == gb: draw += 1; sd += 1
                elif (ea > .5) == (ga > gb): fav += 1; sf += 1
                else: up += 1; su += 1
            gd = abs(ga-gb); mult = 1 if gd <= 1 else 1.5 if gd == 2 else (11+gd)/8
            dl = 20*mult*(sa-ea); elo[a] += dl; elo[b] -= dl
        if si > 0: upset_by_season[s] = round(su/(sf+su+sd)*100, 1)
        for t in elo: elo[t] += (1500-elo[t])*.25
        ppg = [r["ppg"] for r in rows]; bl = baseline[str(len(rows))]
        seasons[s] = dict(matches=len(ms), teams=len(rows), table=rows,
            champion=rows[0]["team"], runner_up=rows[1]["team"],
            champ_pts=rows[0]["pts"], champ_gp=rows[0]["gp"], second_pts=rows[1]["pts"],
            gap_ppg=round(ppg[0]-ppg[1], 4), std=round(st.pstdev(ppg), 4),
            excess_std=round(st.pstdev(ppg)/bl["std"], 3), range=round(ppg[0]-ppg[-1], 3),
            champ_ppg=ppg[0], top4=[r["team"] for r in rows[:4]],
            goals=sum(m[3]+m[4] for m in ms), draws=sum(1 for m in ms if m[3] == m[4]))
    champs = [seasons[s]["champion"] for s in SEASONS]; cc = Counter(champs)
    hhi = sum((v/12)**2 for v in cc.values())
    top4 = [set(seasons[s]["top4"]) for s in SEASONS]
    # returning-club position movement and newcomers
    moves, newcomers = [], []
    for i in range(1, 12):
        prev = {r["team"]: r["pos"] for r in seasons[SEASONS[i-1]]["table"]}
        cur = seasons[SEASONS[i]]["table"]
        moves += [abs(r["pos"]-prev[r["team"]])/len(cur) for r in cur if r["team"] in prev]
        newcomers += [dict(season=SEASONS[i], team=r["team"], pos=r["pos"], of=len(cur))
                      for r in cur if r["team"] not in prev]
    half = lambda ss, k: round(st.mean(seasons[s][k] for s in ss), 4)
    out[l] = dict(name=name, seasons=seasons, champions=dict(cc), champ_list=champs,
        distinct_champs=len(cc), effective_champs=round(1/hhi, 2), most=cc.most_common(1)[0],
        avg_gap=half(SEASONS, "gap_ppg"), avg_std=half(SEASONS, "std"),
        avg_excess=round(st.mean(seasons[s]["excess_std"] for s in SEASONS), 3),
        avg_range=half(SEASONS, "range"), champ_ppg=half(SEASONS, "champ_ppg"),
        close=sum(1 for s in SEASONS if seasons[s]["gap_ppg"] <= 0.08),
        blowouts=sum(1 for s in SEASONS if seasons[s]["gap_ppg"] >= 0.35),
        top4_clubs=len(set().union(*top4)),
        new_top4=round(st.mean(len(top4[i]-top4[i-1]) for i in range(1, 12)), 2),
        movement=round(st.mean(moves), 3), newcomers=newcomers,
        distinct_clubs=len(set(r["team"] for s in SEASONS for r in seasons[s]["table"])),
        upset_pct=round(up/n*100, 1), fav_pct=round(fav/n*100, 1), draw_pct=round(draw/n*100, 1),
        brier=round(brier/n, 4), elo_matches=n, upset_by_season=upset_by_season,
        gap_first6=half(SEASONS[:6], "gap_ppg"), gap_last6=half(SEASONS[6:], "gap_ppg"),
        excess_first6=round(st.mean(seasons[s]["excess_std"] for s in SEASONS[:6]), 3),
        excess_last6=round(st.mean(seasons[s]["excess_std"] for s in SEASONS[6:]), 3),
        matches=sum(seasons[s]["matches"] for s in SEASONS),
        goals_per_match=round(sum(seasons[s]["goals"] for s in SEASONS)/sum(seasons[s]["matches"] for s in SEASONS), 2))
    print(name, {k: out[l][k] for k in ("champions","effective_champs","avg_gap","avg_excess","new_top4","upset_pct","close","blowouts","top4_clubs","movement")})

# ---------- the index ----------
TESTS = [("variety", "effective_champs", True), ("margin", "avg_gap", False),
         ("spread", "avg_excess", False), ("churn", "new_top4", True),
         ("upsets", "upset_pct", True)]
points = {l: {} for l in LEAGUES}
for tname, key, high in TESTS:
    order = sorted(LEAGUES, key=lambda l: out[l][key], reverse=high)
    i = 0
    while i < 5:
        j = i
        while j+1 < 5 and out[order[j+1]][key] == out[order[i]][key]: j += 1
        for k in range(i, j+1): points[order[k]][tname] = round(st.mean([5-x for x in range(i, j+1)]), 2)
        i = j+1
WEIGHTS = dict(equal=dict(variety=1, margin=1, spread=1, churn=1, upsets=1),
    title_first=dict(variety=2, margin=2, spread=1, churn=1, upsets=1),
    matchday_first=dict(variety=1, margin=1, spread=1, churn=2, upsets=2),
    no_title=dict(variety=0, margin=0, spread=1, churn=1, upsets=1))
scores = {w: {l: round(sum(points[l][t]*wt[t] for t in wt), 2) for l in LEAGUES}
          for w, wt in WEIGHTS.items()}
print("points", json.dumps(points)); print("scores", json.dumps(scores))
res = dict(parameters=P, baseline=baseline, leagues=out, tests=[t[0] for t in TESTS],
           points=points, weights=WEIGHTS, scores=scores,
           total_matches=sum(out[l]["matches"] for l in LEAGUES))
json.dump(res, open(os.path.join(BASE, "results.json"), "w"), indent=1, ensure_ascii=False)
json.dump(P, open(os.path.join(BASE, "parameters.json"), "w"), indent=1)
print("total matches", res["total_matches"], "seconds", round(time.time()-t0, 1))
