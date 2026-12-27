"""One number per team: how many points per 100 possessions better than an average D1 team it is.
Every game is used at once, so beating a good team counts for more.
Run  python ratings.py  to see the top 25."""
import numpy as np
from database_import import games, last_games, team_names

HOME = 6.3          # points per 100 possessions the home team gains
PULL = 3           # the starting rating counts as this many games
CARRY = 1.0        # share of last season's final rating a team starts with
SMALL = -22.0      # starting rating for schools outside D1
MAX_MARGIN = 40    # blowouts count as this much at most
MIN_GAMES = 15     # fewer games than this last season = outside D1


def one_row_per_game(games):
  rows = games[["game_id", "team_id", "home_team_id", "points", "ppp"]].copy()
  rows["poss"] = rows["points"] / rows["ppp"]
  both = rows.merge(rows, on="game_id", suffixes=("", "_opp"))
  both = both[both["team_id"] < both["team_id_opp"]]

  poss = (both["poss"] + both["poss_opp"]) / 2
  margin = 100 * (both["points"] - both["points_opp"]) / poss
  margin = margin.clip(-MAX_MARGIN, MAX_MARGIN)

  # +1 if the first team is home, -1 if the other team is, 0 if home_team_id is blank (neutral)
  side = np.where(both["home_team_id"].isna(), 0,
                  np.where(both["home_team_id"] == both["team_id"], 1, -1))
  return both["team_id"].to_numpy(), both["team_id_opp"].to_numpy(), (margin - side * HOME).to_numpy()


def solve(games, start):
  """Finds the ratings where (team rating - opponent rating) fits every margin best,
  while pulling each team toward its starting rating."""
  team, opponent, margin = one_row_per_game(games)
  ids = sorted(set(team) | set(opponent) | set(start))
  row = {team_id: i for i, team_id in enumerate(ids)}

  left = np.eye(len(ids)) * PULL
  right = PULL * np.array([start.get(team_id, SMALL) for team_id in ids])

  for t, o, m in zip(team, opponent, margin):
    a, b = row[t], row[o]
    left[a, a] += 1
    left[b, b] += 1
    left[a, b] -= 1
    left[b, a] -= 1
    right[a] += m
    right[b] -= m

  return dict(zip(ids, np.linalg.solve(left, right)))


# last season: D1 teams start at 0, then the final ratings are centered so the average is 0
game_counts = last_games["team_id"].value_counts()
d1_teams = [team_id for team_id, n in game_counts.items() if n >= MIN_GAMES]
last_ratings = solve(last_games, {team_id: 0.0 for team_id in d1_teams})
average = np.mean([last_ratings[team_id] for team_id in d1_teams])

# this season: start from last season's rating, then let the games move it
start = {team_id: CARRY * (last_ratings[team_id] - average) for team_id in d1_teams}
ratings = solve(games, start)


def rating(team_id):
  return ratings.get(team_id, SMALL)


if __name__ == "__main__":
  names = dict(zip(team_names["team_id"], team_names["team_name"]))
  best = sorted(ratings, key=ratings.get, reverse=True)[:25]
  for place, team_id in enumerate(best, 1):
    print(f"{place:2d}. {names[team_id]} ({team_id}): {ratings[team_id]:+.1f}")
