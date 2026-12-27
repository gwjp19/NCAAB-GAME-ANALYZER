from database_import import games, last_games

LAST_GAMES = 10        # how many games to carry over from the end of last season
PHASE_OUT = 30         # the carried-over games are gone once a team has played this many
MIN_LAST_SEASON = 15   # skip the carry-over for teams with fewer games than this last season


def add_game_stats(games):
  games["drb"] = (
    games["total_rebounds"] - games["offensive_rebounds"]
  )
  games["drba"] = (
    games["total_rebounds_allowed"] - games["offensive_rebounds_allowed"]
  )

  games["orb%"] = (
    games["offensive_rebounds"] / (games["offensive_rebounds"] + games["drba"])
  )
  games["orb%a"] = (
    games["offensive_rebounds_allowed"] / (games["offensive_rebounds_allowed"] + games["drb"])
  )

  games["avg_opp_sos_papp"] = games.groupby("team_id")[
      "opp_avg_sos_papp"
  ].transform("mean")

  games["avg_opp_sos_ppp"] = games.groupby("team_id")[
      "opp_avg_sos_ppp"
  ].transform("mean")

  games["adj_ppp"] = games["ppp"] / games["avg_opp_sos_papp"]
  games["adj_papp"] = games["papp"] / games["avg_opp_sos_ppp"]

  games["possessions"] = (
    games["points"] / games["ppp"]
  )

  return games.dropna(subset=["adj_ppp", "adj_papp"])


def list_stats(games_for_stats):
  return games_for_stats.groupby(["team_id"]).agg(
    fga = ("feild_goals_attempted", list),
    orb = ("offensive_rebounds", list),
    tb = ("total_rebounds", list),
    tov = ("turnovers", list),
    pf = ("personal_fouls", list),
    fgaa = ("feild_goal_attempts_allowed", list),
    orba = ("offensive_rebounds_allowed", list),
    tba = ("total_rebounds_allowed", list),
    tovf = ("turnovers_forced", list),
    fd = ("fouls_drawn", list),
    drb = ("drb", list),
    drba = ("drba", list),
    orb_per = ("orb%", list),
    orb_pera = ("orb%a", list),
    ppp = ("adj_ppp", list),
    papp = ("adj_papp", list),
    poss = ("possessions", list)
  )


def old_game_weight(games_played):
  """What one of last season's games counts for. A game this season always counts as 1.
  Starts at 1 and drops evenly to 0 at PHASE_OUT games: 0 games 1.0, 15 games 0.5, 30 games 0."""
  return max(0, 1 - games_played / PHASE_OUT)


def get_stats(data, weights):
  total = sum(weights)
  mean = sum(w * x for w, x in zip(weights, data)) / total
  variance = sum(w * (x - mean) ** 2 for w, x in zip(weights, data)) / total
  sd = variance ** 0.5

  return {
    "mean" : mean,
    "variance" : variance,
    "sd" : sd,
    "min" : min(data),
    "max" : max(data)
  }

stats_columns = [
  "fga", "orb", "tb", "tov", "pf",
  "fgaa", "orba", "tba", "tovf",
  "fd", "drb", "drba", "orb_per", "orb_pera", "ppp", "papp", "poss"
]

this_season = add_game_stats(games)
last_season = add_game_stats(last_games)

# the final 10 games of every team that played a real schedule last season
last_season_size = last_season.groupby("team_id")["game_id"].transform("count")
final_games = last_season[last_season_size >= MIN_LAST_SEASON].groupby("team_id").tail(LAST_GAMES)

new_lists = list_stats(this_season).to_dict("index")
old_lists = list_stats(final_games).to_dict("index")

stats = {}
games_played = {}
old_weights = {}

for team_id in set(new_lists) | set(old_lists):
  new = new_lists.get(team_id, {stat: [] for stat in stats_columns})
  old = old_lists.get(team_id, {stat: [] for stat in stats_columns})

  n_new = len(new["fga"])
  weight = old_game_weight(n_new)
  if weight == 0:                
    old = {stat: [] for stat in stats_columns}
  n_old = len(old["fga"])

  weights = [1] * n_new + [weight] * n_old
  stats[team_id] = {
    stat: get_stats(new[stat] + old[stat], weights) for stat in stats_columns
  }
  games_played[team_id] = n_new
  old_weights[team_id] = weight * n_old


