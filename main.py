from math_stuff import simulate
from sim import team_a_name, team_a, team_b_name, team_b
import matplotlib.pyplot as plt
import numpy as np
import os
from sklearn.calibration import calibration_curve

SIDE_A = 0   

results = simulate(side_a=SIDE_A)
points_a = results["points_a"]
points_b = results["points_b"]

def win_percentage(a_values, b_values):
  return np.mean(a_values > b_values)

pred_wins = win_percentage(points_a, points_b)

print(f"TEAM A: {team_a_name} ({team_a})")
print(f"TEAM B: {team_b_name} ({team_b})")
print(f"WIN PROBABILITY: {pred_wins:.1%}")


