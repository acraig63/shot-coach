import json
from datetime import date
from pathlib import Path

import joblib

from features import SPOTS, make_features

SHOTS_PER_SPOT = 5
FOLDER = Path(__file__).parent
ROUNDS_FILE = FOLDER / "rounds.json"
MODEL_FILE = FOLDER / "coach_model.joblib"

# The model picks the problem. These tips are written by hand, so change them to what you'd say.
TIPS = {
    "not enough legs": "Use more legs and hold your follow-through.",
    "too much power": "Ease off the power and aim for a higher, softer arc.",
    "aim drifts left": "Check that your elbow and follow-through point at the rim, not left of it.",
    "aim drifts right": "Check that your elbow and follow-through point at the rim, not right of it.",
    "no clear problem": "Your misses don't follow a pattern. Keep shooting!",
}


def ask(question, choices):
    answer = input(question).upper()
    while answer not in choices:
        print("Please type one of these:", ", ".join(choices))
        answer = input(question).upper()
    return answer


def record_round():
    shots = []
    for spot in SPOTS:
        for shot_number in range(SHOTS_PER_SPOT):
            print(spot, "shot", shot_number + 1)
            made = ask("Did the shot go in? (Y/N) ", ["Y", "N"]) == "Y"
            if made:
                miss_distance = None
                miss_direction = None
            else:
                miss_distance = ask("Was the distance short, long, or perfect? (S/L/P) ", ["S", "L", "P"])
                miss_direction = ask("Was the direction straight, left, or right? (S/L/R) ", ["S", "L", "R"])
            shots.append({"spot": spot, "made": made, "miss_distance": miss_distance, "miss_direction": miss_direction})
    return shots


def load_rounds():
    if ROUNDS_FILE.exists():
        return json.loads(ROUNDS_FILE.read_text())
    return []


def save_rounds(rounds):
    ROUNDS_FILE.write_text(json.dumps(rounds, indent=2))


def percent_made(shots):
    made = 0
    for shot in shots:
        if shot["made"]:
            made = made + 1
    return round(100 * made / len(shots))


def show_scores(shots):
    print(f"\nScore: {percent_made(shots)}%")
    for spot in SPOTS:
        spot_shots = [shot for shot in shots if shot["spot"] == spot]
        print(f"  {spot}: {percent_made(spot_shots)}%")


def show_progress(shots, old_rounds):
    if not old_rounds:
        print("\nThis is your baseline round. Future rounds will be compared to it.")
        return
    now = percent_made(shots)
    last = percent_made(old_rounds[-1]["shots"])
    baseline = percent_made(old_rounds[0]["shots"])
    print(f"\nCompared to last round: {now - last:+} points")
    print(f"Compared to your baseline: {now - baseline:+} points")


def show_ai_advice(shots, model):
    misses = [shot for shot in shots if not shot["made"]]
    if len(misses) < 5:
        print("\nAI coach: too few misses to find a pattern. Nice shooting!")
        return
    chances = model.predict_proba([make_features(shots)])[0]
    ranked = sorted(zip(chances, model.classes_), reverse=True)
    best_problem = ranked[0][1]

    print("\nAI coach thinks:")
    for chance, problem in ranked[:3]:
        print(f"  {problem}: {chance:.0%}")
    print(f"Tip: {TIPS[best_problem]}")


def main():
    # Check for the model first, so you don't find out it's missing after a whole round
    if not MODEL_FILE.exists():
        print("No model yet. Run this first: python train.py")
        return
    model = joblib.load(MODEL_FILE)

    old_rounds = load_rounds()
    shots = record_round()
    save_rounds(old_rounds + [{"date": str(date.today()), "shots": shots}])
    print("\nRound saved.")

    show_scores(shots)
    show_progress(shots, old_rounds)
    show_ai_advice(shots, model)


if __name__ == "__main__":
    main()
