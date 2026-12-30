def ask(question, choices):
    answer = input(question).upper()
    while answer not in choices:
        print("Please type one of these:", ", ".join(choices))
        answer = input(question).upper()
    return answer


spots = ["left_corner3", "right_corner3", "left_45", "right_45", "top3", "right_elbow", "left_elbow"]
SHOTS_PER_SPOT = 2

shots = []

for spot in spots:
    for shot_number in range(SHOTS_PER_SPOT):
        print(spot, "shot", shot_number + 1)
        made = ask("Did the shot go in? (Y/N) ", ["Y", "N"]) == "Y"

        if made:
            miss_distance = None
            miss_direction = None
        else:
            miss_distance = ask("Was the distance short, long, or perfect? (S/L/P) ", ["S", "L", "P"])
            miss_direction = ask("Was the direction straight, left, or right? (S/L/R) ", ["S", "L", "R"])

        shot = {"spot": spot, "made": made, "miss_distance": miss_distance, "miss_direction": miss_direction}
        shots.append(shot)

total_made = 0
for shot in shots:
    if shot["made"]:
        total_made = total_made + 1

print(f"\nScore: {total_made}/{len(shots)}")

for spot in spots:
    spot_made = 0
    for shot in shots:
        if shot["made"] and shot["spot"] == spot:
            spot_made = spot_made + 1
    print(f"{spot}: {spot_made}/{SHOTS_PER_SPOT}")