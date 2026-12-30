"""Trains the shot coach model on pretend shooters. Run: python train.py"""

import random
from pathlib import Path

import joblib
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from features import ELBOWS, SPOTS, make_features

MODEL_FILE = Path(__file__).parent / "coach_model.joblib"
PROBLEMS = ["not enough legs", "too much power", "aim drifts left", "aim drifts right", "no clear problem"]


def pretend_round(problem, shots_per_spot):
    """Make up one round for a shooter who has this problem."""
    skill = random.uniform(0.25, 0.65)      # how often they score
    strength = random.uniform(1.5, 5)       # how badly they have the problem
    shots = []
    for spot in SPOTS:
        # How likely each kind of miss is, before adding the problem
        distance = {"S": 1, "L": 1, "P": 1}
        direction = {"L": 1, "R": 1, "S": 1.5}

        if problem == "not enough legs":
            # Weak legs show up more on threes than at the elbows
            distance["S"] *= 1 + (strength - 1) * 0.4 if spot in ELBOWS else strength
        elif problem == "too much power":
            distance["L"] *= strength
        elif problem == "aim drifts left":
            direction["L"] *= strength
        elif problem == "aim drifts right":
            direction["R"] *= strength

        for _ in range(shots_per_spot):
            made = random.random() < skill
            shots.append({
                "spot": spot,
                "made": made,
                "miss_distance": None if made else random.choices(list(distance), distance.values())[0],
                "miss_direction": None if made else random.choices(list(direction), direction.values())[0],
            })
    return shots


def pretend_data(how_many, shots_per_spot):
    features = []   # what the model looks at
    labels = []     # the right answers
    for _ in range(how_many):
        problem = random.choice(PROBLEMS)
        features.append(make_features(pretend_round(problem, shots_per_spot)))
        labels.append(problem)
    return features, labels


def main():
    random.seed(1)
    features, labels = pretend_data(5000, shots_per_spot=5)

    # Hide 20% of the shooters so we can test on ones the model has never seen
    train_x, test_x, train_y, test_y = train_test_split(features, labels, test_size=0.2, random_state=1)

    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    model.fit(train_x, train_y)     # <- this line is the learning

    print(f"Trained on {len(train_x)} pretend shooters, tested on {len(test_x)} new ones.")
    print(f"Correct: {accuracy_score(test_y, model.predict(test_x)):.0%} (guessing would get about {1 / len(PROBLEMS):.0%})")

    for shots_per_spot in [2, 10]:
        x, y = pretend_data(1000, shots_per_spot)
        print(f"With {shots_per_spot} shots per spot: {accuracy_score(y, model.predict(x)):.0%}")

    joblib.dump(model, MODEL_FILE)
    print(f"Saved the model to {MODEL_FILE.name}")


if __name__ == "__main__":
    main()
