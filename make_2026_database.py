"""Builds 2026database.db (the 2026-27 season) in the same layout as 2025database.db.
Run it again any time to pull in the newest games:  python make_2026_database.py
Box scores are the free public files from github.com/sportsdataverse/sportsdataverse-data.
Needs: pip install pandas pyarrow"""
import os
import sqlite3
import urllib.request
import pandas as pd

SEASON = 2027                      # the public files name a season by the year it ends
DATABASE = "2026database.db"
OLD_DATABASE = "2025database.db"   # table layout and team names come from here
URL = "https://github.com/sportsdataverse/sportsdataverse-data/releases/download/"


def download(folder, kind=None):
  path = f"{kind or folder}_{SEASON}.parquet"
  urllib.request.urlretrieve(f"{URL}{folder}/{path}", path)
  table = pd.read_parquet(path)
  os.remove(path)
  return table


box = download("ncaa_mbb_team_box")
players = download("ncaa_mbb_player_box")
schedule = download("espn_mens_college_basketball_schedules", "mbb_schedule")

# fouls, steals and the date are only in the player file
extra = players.groupby(["contest_id", "team"]).agg(
  pf=("pf", "sum"), stl=("stl", "sum"), game_date=("game_date", "first")
).reset_index()
box = box.merge(extra, on=["contest_id", "team"]).drop_duplicates(["contest_id", "team"])
box = box[box.groupby("contest_id")["team"].transform("count") == 2]

# same team ids as the older databases. A school not seen before gets a new id from 9500000 up.
ids = pd.read_csv("team_ids.csv").set_index("team")["team_id"].to_dict()
next_id = max(9_500_000, max(ids.values()) + 1)
for team in sorted((set(box["team"]) | set(box["home"])) - set(ids)):
  ids[team] = next_id
  next_id += 1
pd.Series(ids, name="team_id").rename_axis("team").to_csv("team_ids.csv")


# games at neutral sites get no home team, so nobody is credited with home court
neutral_ids = set(schedule.loc[schedule["neutral_site"] == True, "game_id"].astype(str))
neutral = box["espn_game_id"].astype(str).str.replace(".0", "", regex=False).isin(neutral_ids)


def whole(column):
  return box[column].fillna(0).astype(int)


games = pd.DataFrame({
  "game_id": box["contest_id"].astype(int),
  "season_id": SEASON,
  "team_id": box["team"].map(ids),
  "game_date": box["game_date"],
  "home_team_id": box["home"].map(ids).astype("Int64").mask(neutral),
  "points": whole("pts"),
  "field_goals_made": whole("fgm"),
  "field_goals_attempted": whole("fga"),
  "three_points_made": whole("tpm"),
  "three_points_attempted": whole("tpa"),
  "free_throws_made": whole("ftm"),
  "free_throws_attempted": whole("fta"),
  "offensive_rebounds": whole("orb"),
  "total_rebounds": whole("orb") + whole("drb"),
  "assists": whole("ast"),
  "turnovers": whole("to"),
  "personal_fouls": whole("pf"),
  "steals": whole("stl"),
  "blocked_shots": whole("blk"),
})
games["ppp"] = games["points"] / (
  games["field_goals_attempted"] - games["offensive_rebounds"]
  + games["turnovers"] + 0.475 * games["free_throws_attempted"]
)

# the "allowed" columns are the other team's numbers from the same game
ALLOWED = {
  "field_goals_attempted": "field_goal_attempts_allowed",
  "offensive_rebounds": "offensive_rebounds_allowed",
  "total_rebounds": "total_rebounds_allowed",
  "turnovers": "turnovers_forced",
  "personal_fouls": "fouls_drawn",
  "ppp": "papp",
}
other = games[["game_id", "team_id"] + list(ALLOWED)].rename(columns={"team_id": "other_id", **ALLOWED})
games = games.merge(other, on="game_id")
games = games[games["team_id"] != games["other_id"]].drop(columns="other_id")
games = games.iloc[pd.to_datetime(games["game_date"], format="%m/%d/%Y").argsort(kind="stable")]

old = sqlite3.connect(OLD_DATABASE)
layout = [row[0] for row in old.execute("SELECT sql FROM sqlite_master WHERE type = 'table'")]
names = dict(old.execute("SELECT team_id, team_name FROM teams"))
old.close()

short_names = {team_id: team for team, team_id in ids.items()}
teams = pd.DataFrame({"team_id": sorted(set(games["team_id"]))})
teams["team_name"] = [names.get(t, short_names[t]) for t in teams["team_id"]]

# write to a spare file first, so a failed run can't damage the database you have
spare = DATABASE + ".new"
if os.path.exists(spare):
  os.remove(spare)
new = sqlite3.connect(spare)
for sql in layout:
  new.execute(sql)
games.to_sql("team_game_stats", new, if_exists="append", index=False)
teams.to_sql("teams", new, if_exists="append", index=False)
new.commit()
new.close()
os.replace(spare, DATABASE)

print(f"{DATABASE}: {games['game_id'].nunique()} games, {len(teams)} teams, "
      f"{games['game_date'].iloc[0]} to {games['game_date'].iloc[-1]}, "
      f"{games['home_team_id'].isna().sum() // 2} at neutral sites")
