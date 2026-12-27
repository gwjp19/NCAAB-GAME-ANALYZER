from team_selection import select_teams
import numpy as np

n = 10000

team_a, team_b, team_a_stats, team_b_stats, team_a_name, team_b_name = select_teams()

STAT_KEYS = ["fga", "fgaa", "orb", "orba", "tov", "tovf", "pf", "fd",
             "drb", "drba", "orb_per", "ppp", "papp", "poss"]


def simulated_stats(stat_data, size=n):
  z = np.random.normal(size=size)
  bad = np.abs(z) > 3
  while bad.any():
    z[bad] = np.random.normal(size=bad.sum())
    bad = np.abs(z) > 3
  return stat_data["mean"] + stat_data["sd"] * z

sim_a = {key: simulated_stats(team_a_stats[key]) for key in STAT_KEYS}
sim_b = {key: simulated_stats(team_b_stats[key]) for key in STAT_KEYS}

