# NCAAB Game Analyzer

This is a custom-designed Monte Carlo model meant to predict college basketball games as accurately as possible using only game stats (for now). It simulates each game 10,000 times. I tested the first version against the market incorrectly: I ignored the gap between buy and sell prices, so its 13.6% return per bet was too high. With real prices and fees, the profit is not statistically significant.

## Example

Duke against Michigan on a neutral court, using games through December 23, 2026:

```
$ python main.py
Team A ID:1782
Team B ID:1845
Duke University: 13 games this season, last season's games count as 5.7
University of Michigan: 13 games this season, last season's games count as 5.7
TEAM A: Duke University (1782)
TEAM B: University of Michigan (1845)
WIN PROBABILITY: 69.8%
```

The win probability is Team A's. It moves by about half a point between runs because the simulations are random.

## How it works

The model breaks games into two parts, pace and efficiency (the same two building blocks KenPom uses).

1. **Pace.** A regression formula predicts possessions from both teams' shots, fouls, rebounds, turnovers and usual pace. (The usual possession formula is FGA - ORB + TOV + 0.475 × FTA.)
2. **Scoring level.** A second formula predicts each team's points per possession (PPP) from both teams' offensive and defensive efficiency, adjusted for the toughness of the opponents they've played.
3. **Team strength.** One rating per team is used to calculate the gap between the two teams' PPP. It's how many points per 100 possessions better they are than the average D1 team. Ratings are calculated from every game at once, so beating a good team counts for more.
4. **Simulation.** It simulates the game 10,000 times with random swings in both pace and efficiency. Both teams share the same pace, and their PPP swings are correlated. The win probability is the share of those games that Team A wins.

To make up for the lack of early-season data, the model takes each team's last ten games from the previous season and fades them out by game 30. Each team's strength rating also starts from where it ended last season.

## Results

**Against the market.** I compared each version with Polymarket US prices 12 hours before tip, on about 4,430 games from December 13, 2025 to December 23, 2026. Each team's stats and rating use only games from earlier days. Lower log loss is better.

| | Winners picked | Log loss |
|---|---|---|
| V1: each season starts from zero | 68.1% | 0.669 |
| + last season's final 10 games | 69.3% | 0.584 |
| **+ team strength rating (current version)** | **69.9%** | **0.561** |
| Market | 70.0% | 0.540 |

The model picks winners about as often as the market does, but the market's probabilities are still better.

**On seasons not used to tune it.** I chose the rating's settings on 2018 to 2022. On 17,193 games from 2023 to 2025, it cut log loss from 0.567 to 0.542.

**This season**, when the model gives a team a 75% chance, that team wins about 74% of the time:

![Predicted chance against actual win rate](win_rates.png)

**Betting.** Results use the listed buy price plus fees. ± is two standard errors.

| Test | Bets | Return per bet |
|---|---|---|
| V1, when it picked the market's underdog, February to April 2026 | 215 | +5.6% ± 14.4 |
| Current version, same rule, all 4,432 games | 408 | +2.8% ± 10.5 |
| Current version, every bet it rated 3¢ or more underpriced | 1,714 | -22.7% ± 7.3 |

The first two could easily be luck. The third is a clear loss: when the model and the market disagree by a lot, the market is usually right. I don't have a betting edge.

I've used these seasons in several rounds of testing, so new games will be the fairest test.

## Run it

You need Python 3 and these packages:

```
pip install pandas numpy matplotlib scikit-learn pyarrow
python main.py
```

It asks for two team IDs, which are listed in `team_ids.csv`.

- **Home court:** the default is a neutral court. In `main.py`, set `SIDE_A = 1` if Team A is home or `-1` if it is away.
- **Newest games:** `python make_2026_database.py` downloads this season's latest box scores.
- **Top 25:** `python ratings.py` prints the highest-rated teams.

The box scores come from the public [sportsdataverse](https://github.com/sportsdataverse/sportsdataverse-data) files. The market prices and backtest code aren't in this repo.

## Limitations

- It doesn't know about injuries or who is playing.
- It rates teams, not individual players.
- It is still behind the market, and the gap is wider so far this season (0.562 against 0.522) than last season (0.561 against 0.552).

## What's next

- Add injury and availability reports.
- Look for the underdogs most likely to win, instead of trying to beat every price.

## AI use

I used Claude, an AI assistant, to help write code, including the 10-game carry-over and the team strength rating, and to run the backtests.
