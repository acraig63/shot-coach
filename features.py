"""Turns a round of shots into the numbers the model looks at."""

SPOTS = ["left_corner3", "right_corner3", "left_45", "right_45", "top3", "right_elbow", "left_elbow"]
ELBOWS = ["right_elbow", "left_elbow"]


def share(shots, key, value):
    """What fraction of these shots have this value? (0.0 to 1.0)"""
    matches = 0
    for shot in shots:
        if shot[key] == value:
            matches = matches + 1
    return matches / len(shots)


def make_features(shots):
    threes = [shot for shot in shots if shot["spot"] not in ELBOWS]
    elbows = [shot for shot in shots if shot["spot"] in ELBOWS]
    return [
        share(shots, "made", True),
        share(threes, "miss_distance", "S"),
        share(elbows, "miss_distance", "S"),
        share(shots, "miss_distance", "L"),
        share(shots, "miss_direction", "L"),
        share(shots, "miss_direction", "R"),
    ]
