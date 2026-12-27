import numpy as np
from sim import team_a, team_b, team_a_stats, team_b_stats, team_a_name, team_b_name, n
from ratings import rating


def expected_possessions(t, o):
  return (-13.207
          + 0.0972 * t["fga"]["mean"] - 0.0834 * t["orb"]["mean"] + 0.0073 * t["fd"]["mean"]
          + 0.0355 * t["tov"]["mean"] + 0.5114 * t["poss"]["mean"]
          + 0.1631 * o["fgaa"]["mean"] + 0.0505 * o["pf"]["mean"]
          - 0.0843 * o["drb"]["mean"] + 0.0752 * o["tovf"]["mean"]
          + 0.4466 * o["poss"]["mean"])


def expected_ppp(t, o, side=0):
  return (0.2724
          + 0.5786 * t["ppp"]["mean"] - 0.1462 * t["papp"]["mean"]
          - 0.1579 * o["ppp"]["mean"] + 0.4775 * o["papp"]["mean"]
          + 0.0278 * side)


RHO = 0.21            
PPP_SD = 0.137        
PACE_SD = 4.7         
TEAM_POSS_SD = 0.9     


RATING_WEIGHT = 1.0    # 1 = the rating gap sets who scores better, 0 = old version


def simulate(side_a=0, num=n, seed=None):
  rng = np.random.default_rng(seed)

  pred_poss_a = expected_possessions(team_a_stats, team_b_stats)
  pred_poss_b = expected_possessions(team_b_stats, team_a_stats)
  pred_ppp_a = expected_ppp(team_a_stats, team_b_stats, side=side_a)
  pred_ppp_b = expected_ppp(team_b_stats, team_a_stats, side=-side_a)

  # swap the old points-per-possession gap for the rating gap (home court is left alone)
  old_gap = expected_ppp(team_a_stats, team_b_stats) - expected_ppp(team_b_stats, team_a_stats)
  rating_gap = (rating(team_a) - rating(team_b)) / 100
  shift = RATING_WEIGHT * (rating_gap - old_gap) / 2
  pred_ppp_a += shift
  pred_ppp_b -= shift

  z_game = rng.standard_normal(num)
  ppp_a = pred_ppp_a + PPP_SD * (np.sqrt(RHO) * z_game + np.sqrt(1 - RHO) * rng.standard_normal(num))
  ppp_b = pred_ppp_b + PPP_SD * (np.sqrt(RHO) * z_game + np.sqrt(1 - RHO) * rng.standard_normal(num))

  pace = PACE_SD * rng.standard_normal(num)
  poss_a = pred_poss_a + pace + TEAM_POSS_SD * rng.standard_normal(num)
  poss_b = pred_poss_b + pace + TEAM_POSS_SD * rng.standard_normal(num)

  return {
    "pred_poss_a": pred_poss_a, "pred_poss_b": pred_poss_b,
    "pred_ppp_a": pred_ppp_a, "pred_ppp_b": pred_ppp_b,
    "poss_a": poss_a, "poss_b": poss_b,
    "ppp_a": ppp_a, "ppp_b": ppp_b,
    "points_a": poss_a * ppp_a, "points_b": poss_b * ppp_b,
  }


if __name__ == "__main__":
  out = simulate(side_a=0)        
  points_a, points_b = out["points_a"], out["points_b"]

  win_a = np.mean(points_a > points_b)
  margin = points_a - points_b
  total = points_a + points_b

  print(f"{team_a_name} vs {team_b_name}")
  print(f"Expected ppp:        {out['pred_ppp_a']:.3f} vs {out['pred_ppp_b']:.3f}")
  print(f"Expected possessions: {out['pred_poss_a']:.1f} vs {out['pred_poss_b']:.1f}")
  print(f"Average points:      {points_a.mean():.1f} vs {points_b.mean():.1f}")
  print(f"Win probability:     {team_a_name} {win_a:.1%}, {team_b_name} {1 - win_a:.1%}")
  print()
  print(f"Margin sd: {margin.std():.1f}   Total points sd: {total.std():.1f}")
