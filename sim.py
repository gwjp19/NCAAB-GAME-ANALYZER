from team_selection import select_teams
from database_import import team_data
import numpy as np

n = 10000

team_a, team_b, team_a_stats, team_b_stats, team_a_name, team_b_name = select_teams()

STAT_KEYS = ["fga", "fgaa", "orb", "orba", "tov", "tovf", "pf", "fd",
             "drb", "drba", "orb_per", "ppp", "papp", "poss"]


def simulated_stats(stat_data, size=n):
  """Draw `size` values from a normal curve built from the stat's mean and sd.
  Draws more than 3 sd from the mean are redrawn (not dropped), so every
  array always has exactly `size` values."""
  z = np.random.normal(size=size)
  bad = np.abs(z) > 3
  while bad.any():
    z[bad] = np.random.normal(size=bad.sum())
    bad = np.abs(z) > 3
  return stat_data["mean"] + stat_data["sd"] * z

sim_a = {key: simulated_stats(team_a_stats[key]) for key in STAT_KEYS}
sim_b = {key: simulated_stats(team_b_stats[key]) for key in STAT_KEYS}

