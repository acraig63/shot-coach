spots = ["left_corner3", "right_corner3", "left_45", "right_45", "top3", "right_elbow", "left_elbow"]
SHOTS_PER_SPOT = 2

for spot in spots:
    for shot_number in range(SHOTS_PER_SPOT):
        print(spot, "shot", shot_number + 1)