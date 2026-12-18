# Generated facts — video 002 (don't edit by hand; run simulation.py)

50,000 replays x 15 seasons = 750,000. Base seed 20261218, season i uses seed + i. Goals model: ah=0.26719 aa=0.30535 b=0.2102, so equal teams expect 1.482 goals at home and 1.196 away. Real draw rate 23.9%; simulated 23.5–24.9% per season. Points are on-pitch points; the two 2023-24 deductions (Everton -8, Nott'm Forest -4) change neither the champion nor the relegated clubs.

## Season by season
| Season | Real champion | Pts | August chance | Titles/50k | Favourite | Favourite's chance | Favourite finished | Median simulated champion pts | Real relegated clubs (chance) |
|---|---|---|---|---|---|---|---|---|---|
| 2011-12 | Man City | 89 | 15.042% | 7521 | Man United | 36.588% | 2 | 73 | Bolton Wanderers 36pts (24.92%), Blackburn 31pts (23.41%), Wolves 25pts (34.35%) |
| 2012-13 | Man United | 89 | 38.996% | 19498 | Man City | 47.768% | 2 | 80 | Wigan 36pts (15.55%), Reading 28pts (31.32%), QPR 25pts (39.43%) |
| 2013-14 | Man City | 86 | 17.554% | 8777 | Man United | 46.408% | 7 | 79 | Norwich 33pts (18.34%), Fulham 32pts (22.24%), Cardiff 30pts (29.6%) |
| 2014-15 | Chelsea | 87 | 19.694% | 9847 | Man City | 46.098% | 2 | 82 | Hull 35pts (40.89%), Burnley 33pts (23.68%), QPR 30pts (45.86%) |
| 2015-16 | Leicester | 81 | 0.016% | 8 | Chelsea | 36.962% | 10 | 80 | Newcastle 37pts (44.61%), Norwich 34pts (40.9%), Aston Villa 17pts (48.48%) |
| 2016-17 | Chelsea | 93 | 4.454% | 2227 | Leicester | 24.17% | 12 | 75 | Hull 34pts (37.16%), Middlesbrough 28pts (36.09%), Sunderland AFC 24pts (17.7%) |
| 2017-18 | Man City | 100 | 11.704% | 5852 | Tottenham | 35.618% | 3 | 81 | Swansea 33pts (22.07%), Stoke 33pts (17.56%), West Brom 31pts (24.11%) |
| 2018-19 | Man City | 98 | 68.572% | 34286 | Man City | 68.572% | 1 | 84 | Cardiff 34pts (26.48%), Fulham 26pts (22.32%), Huddersfield 16pts (50.25%) |
| 2019-20 | Liverpool | 99 | 35.774% | 17887 | Man City | 62.078% | 2 | 86 | Bournemouth 34pts (23.19%), Watford 34pts (19.99%), Norwich 21pts (27.7%) |
| 2020-21 | Man City | 86 | 34.518% | 17259 | Liverpool | 59.114% | 3 | 83 | Fulham 28pts (60.81%), West Brom 26pts (28.07%), Sheffield Utd 23pts (8.68%) |
| 2021-22 | Man City | 93 | 58.39% | 29195 | Man City | 58.39% | 1 | 79 | Burnley 35pts (27.18%), Watford 23pts (28.44%), Norwich 22pts (75.38%) |
| 2022-23 | Man City | 89 | 48.388% | 24194 | Man City | 48.388% | 1 | 84 | Leicester 34pts (3.33%), Leeds 31pts (29.49%), Southampton 25pts (45.98%) |
| 2023-24 | Man City | 91 | 72.216% | 36108 | Man City | 72.216% | 1 | 81 | Luton 26pts (34.51%), Burnley 24pts (28.57%), Sheffield Utd 16pts (41.43%) |
| 2024-25 | Liverpool | 84 | 9.444% | 4722 | Man City | 63.96% | 3 | 84 | Leicester 25pts (24.56%), Ipswich 22pts (38.44%), Southampton 12pts (67.78%) |
| 2025-26 | Arsenal | 85 | 26.702% | 13351 | Liverpool | 36.686% | 5 | 77 | West Ham 39pts (28.54%), Burnley 22pts (67.32%), Wolves 20pts (29.61%) |

## The aggregates the video leans on
- The August favourite won 4 of 15 titles. Add up the favourites' chances and you'd expect 7.4.
- 13 of the 15 real champions were among the three likeliest winners in August. The replays usually know the cast; what they miss is the size of the season.
- The median simulated champion scores between 73 and 86 points, depending on the season, and the real champion matched or beat that median in 15 of 15 seasons.
- Team-seasons finishing outside the middle 90% of their replays: 72 of 300. Luck alone would put about 30 there.
- Above the best of their 50,000 replays (season, team, real pts, replay maximum): [('2015-16', 'Leicester', 81, 76), ('2016-17', 'Chelsea', 93, 91), ('2017-18', 'Man City', 100, 99)]. Below their replay minimum: none.
- Mean absolute error of expected points: 9.2 pts. Typical spread inside the replays themselves, which is pure luck: 7.7.
- In 25.0% of simulated seasons, on average, the team in 18th had 40+ points. In reality nobody went down with more than 39 (West Ham 2025-26).
- Title decided on goal difference (level on points): 5.8% of replays, on average.
- Real champions with 90+ points: 6 of 15. The highest simulated chance of a 90+ point champion in any season: (29.21, '2019-20').

## Biggest gaps (real points − expected points)
- +34.4 Leicester 2015-16: 81 real, 46.64 expected, finished 1, August Elo #12 (1477.1), title 0.016%, top four 1.27%, relegation 14.89%, best replay 76
- +34.1 Chelsea 2016-17: 93 real, 58.91 expected, finished 1, August Elo #7 (1562.1), title 4.454%, top four 27.46%, relegation 0.79%, best replay 91
- +30.8 Man City 2017-18: 100 real, 69.17 expected, finished 1, August Elo #3 (1634.3), title 11.704%, top four 64.66%, relegation 0.01%, best replay 99
- +27.4 Liverpool 2018-19: 97 real, 69.63 expected, finished 2, August Elo #4 (1637.2), title 7.392%, top four 72.54%, relegation 0.01%, best replay 101
- +27.3 Man United 2025-26: 71 real, 43.7 expected, finished 3, August Elo #15 (1477.9), title 0.018%, top four 0.77%, relegation 27.89%, best replay 80
- +26.0 Man City 2011-12: 89 real, 63.0 expected, finished 1, August Elo #3 (1572.8), title 15.042%, top four 57.37%, relegation 0.35%, best replay 93
- +24.1 Nott'm Forest 2024-25: 65 real, 40.9 expected, finished 7, August Elo #19 (1449.6), title 0.0%, top four 0.26%, relegation 38.53%, best replay 73
- +23.6 Arsenal 2022-23: 84 real, 60.36 expected, finished 2, August Elo #5 (1578.6), title 0.728%, top four 33.88%, relegation 0.37%, best replay 92
- +23.6 Liverpool 2013-14: 84 real, 60.37 expected, finished 2, August Elo #7 (1566.0), title 2.042%, top four 25.38%, relegation 0.37%, best replay 90
- +22.5 Liverpool 2021-22: 92 real, 69.47 expected, finished 2, August Elo #2 (1637.4), title 18.164%, top four 76.66%, relegation 0.0%, best replay 100
- -26.2 Sheffield Utd 2020-21: 23 real, 49.16 expected, finished 20, August Elo #11, title 0.018%, relegation 8.68%
- -24.5 Chelsea 2015-16: 50 real, 74.52 expected, finished 10, August Elo #1, title 36.962%, relegation 0.0%
- -24.0 Sheffield Utd 2023-24: 16 real, 40.05 expected, finished 20, August Elo #19, title 0.0%, relegation 41.43%
- -23.5 Southampton 2024-25: 12 real, 35.55 expected, finished 20, August Elo #20, title 0.0%, relegation 67.78%
- -23.3 Wolves 2025-26: 20 real, 43.28 expected, finished 20, August Elo #17, title 0.004%, relegation 29.61%
- -23.1 Leicester 2016-17: 44 real, 67.12 expected, finished 12, August Elo #1, title 24.17%, relegation 0.05%
- -22.7 Huddersfield 2018-19: 16 real, 38.73 expected, finished 20, August Elo #20, title 0.0%, relegation 50.25%
- -22.4 Sunderland AFC 2016-17: 24 real, 46.4 expected, finished 20, August Elo #13, title 0.102%, relegation 17.7%
- -22.1 Aston Villa 2015-16: 17 real, 39.1 expected, finished 20, August Elo #20, title 0.0%, relegation 48.48%
- -21.8 Norwich 2019-20: 21 real, 42.8 expected, finished 20, August Elo #16, title 0.0%, relegation 27.7%

## Title chances, top six each season
- 2011-12: Man United 36.588%, Chelsea 18.534%, Man City 15.042%, Arsenal 10.108%, Liverpool 5.514%, Tottenham 5.172%
- 2012-13: Man City 47.768%, Man United 38.996%, Arsenal 5.506%, Tottenham 3.088%, Everton 1.678%, Chelsea 1.496%
- 2013-14: Man United 46.408%, Man City 17.554%, Arsenal 12.554%, Chelsea 10.888%, Tottenham 7.932%, Everton 2.488%
- 2014-15: Man City 46.098%, Liverpool 20.668%, Chelsea 19.694%, Arsenal 7.234%, Everton 2.74%, Man United 2.424%
- 2015-16: Chelsea 36.962%, Man City 33.592%, Arsenal 19.566%, Man United 6.07%, Liverpool 1.73%, Tottenham 1.124%
- 2016-17: Leicester 24.17%, Arsenal 23.034%, Tottenham 14.228%, Man City 11.862%, Man United 7.674%, Southampton 7.55%
- 2017-18: Tottenham 35.618%, Chelsea 34.188%, Man City 11.704%, Arsenal 7.29%, Liverpool 5.678%, Man United 5.018%
- 2018-19: Man City 68.572%, Tottenham 13.616%, Man United 8.3%, Liverpool 7.392%, Chelsea 1.508%, Arsenal 0.536%
- 2019-20: Man City 62.078%, Liverpool 35.774%, Chelsea 0.698%, Tottenham 0.658%, Arsenal 0.422%, Man United 0.256%
- 2020-21: Liverpool 59.114%, Man City 34.518%, Man United 3.726%, Tottenham 0.784%, Chelsea 0.748%, Arsenal 0.564%
- 2021-22: Man City 58.39%, Liverpool 18.164%, Man United 12.932%, Chelsea 3.268%, Arsenal 2.97%, Tottenham 1.554%
- 2022-23: Man City 48.388%, Liverpool 46.43%, Tottenham 2.086%, Chelsea 2.036%, Arsenal 0.728%, Man United 0.116%
- 2023-24: Man City 72.216%, Arsenal 10.146%, Liverpool 9.358%, Newcastle 3.062%, Man United 2.844%, Brentford 0.738%
- 2024-25: Man City 63.96%, Arsenal 25.08%, Liverpool 9.444%, Chelsea 0.414%, Newcastle 0.318%, Aston Villa 0.314%
- 2025-26: Liverpool 36.686%, Arsenal 26.702%, Man City 25.594%, Chelsea 3.288%, Newcastle 2.294%, Aston Villa 2.074%

## Least likely relegations, and the escapes
- Went down with a 3.33% chance: Leicester 2022-23, 34 pts, 53.13 expected, August Elo #7
- Went down with a 8.68% chance: Sheffield Utd 2020-21, 23 pts, 49.16 expected, August Elo #11
- Went down with a 15.55% chance: Wigan 2012-13, 36 pts, 47.56 expected, August Elo #11
- Went down with a 17.56% chance: Stoke 2017-18, 33 pts, 45.29 expected, August Elo #11
- Went down with a 17.7% chance: Sunderland AFC 2016-17, 24 pts, 46.4 expected, August Elo #13
- Went down with a 18.34% chance: Norwich 2013-14, 33 pts, 45.82 expected, August Elo #11
- Went down with a 19.99% chance: Watford 2019-20, 34 pts, 44.7 expected, August Elo #13
- Went down with a 22.07% chance: Swansea 2017-18, 33 pts, 44.08 expected, August Elo #13
- Survived with a 62.5% chance of going down: Brighton 2019-20, finished 15, 41 pts
- Survived with a 54.39% chance of going down: Fulham 2022-23, finished 10, 52 pts
- Survived with a 50.24% chance of going down: Leeds 2025-26, finished 14, 47 pts
- Survived with a 49.36% chance of going down: Bournemouth 2023-24, finished 12, 48 pts
- Survived with a 47.24% chance of going down: Watford 2017-18, finished 14, 41 pts
- Survived with a 45.16% chance of going down: Aston Villa 2020-21, finished 11, 55 pts
- Survived with a 44.95% chance of going down: Aston Villa 2019-20, finished 17, 35 pts
- Survived with a 41.32% chance of going down: Aston Villa 2014-15, finished 17, 38 pts
