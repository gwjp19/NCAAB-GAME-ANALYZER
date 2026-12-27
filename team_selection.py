from stat_stuff import stats, games_played, old_weights
from database_import import team_names

def select_teams():
  team_a = int(input("Team A ID:"))
  team_b = int(input("Team B ID:"))

  team_a_name = team_names.loc[
    team_names["team_id"] == team_a, "team_name"
  ].iloc[0]

  team_b_name = team_names.loc[
    team_names["team_id"] == team_b, "team_name"
  ].iloc[0]

  for team_id, name in ((team_a, team_a_name), (team_b, team_b_name)):
    print(f"{name}: {games_played[team_id]} games this season, last season's games count as {old_weights[team_id]:.1f}")

  return team_a, team_b, stats[team_a], stats[team_b], team_a_name, team_b_name



