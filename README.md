# NCAAB-GAME-ANALYZER

## Model Version:
This is currently V1, the model has gone through testing against Polymarket odds, new additions over v1 include an updated possession and efficiency formula, home and away court adjustments, and larger testing scrutiny.

### Methodology: 

The model operates on the simple assumption that a game is determined by two things: pace and efficiency, pace is calculated by the predicted possessions in a game and efficiency is calculated by the predicted points per possession, each part is calculated by their own models.

Possessions is calculated using:

-Field Goals Taken/Allowed

-Fouls Drawn/Committed

-Turnovers and Turnovers forced

-Off and Def rebounds and Rebounds allowed

-Possessions per game

The model plugs the variables into the regression calculations to get expected possessions and PPP, it then simulates 10000 games by adding noise, a shared pace term, and correlated PPP misses between the two teams.

### V1 Ressults
using the 1914 games from February 1 2026 to April 5 2026 season as an out of sample evaluation the model produced:

-68% accuracy

-A brier score of 0.2032

-A log loss of 0.5903

-a Sharpe ratio of 1.94 (no spread, and not annualized)

-A return of 13.6% per bet (includes losses, no spread)

-Upset calls won 50.8% of time against 43.3% implied odds 

### Current Limitations
Noted shortcoming of the model are as follows:

-No per player impact or player injury consideration

-No per player adjustments

-The metrics are built form scratch each season meaning early season games are susceptible to noise 

### Future Versions
V2 is expected to be finished in November. It will include the following:

-Per player adjustment 

-Injury and matchup adjustments
