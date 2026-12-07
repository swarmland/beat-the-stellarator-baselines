"""Score fixed radial step lengths and select the best strict-feasible improvement."""
import json
from pathlib import Path

from strict import evaluate_scale


def main():
    reference = json.loads((Path(__file__).parent / "evidence/strict.json").read_text())
    previous = reference["result"]["score"]
    trials = []
    for scale in (2, 4, 8):
        trial = evaluate_scale(scale)
        trial["scale"] = scale
        trials.append(trial)

    eligible = [t for t in trials if t["feasible"] and min(t["margins"].values()) > 0]
    winner = max(eligible, key=lambda t: t["result"]["score"], default=None)
    selected = winner if winner and winner["result"]["score"] > previous else None
    print(json.dumps({
        "reference_score": previous,
        "selected_scale": selected["scale"] if selected else None,
        "trials": trials,
    }, indent=2))
    if selected is None:
        raise SystemExit("No strict-feasible trial improved on scale 1")


if __name__ == "__main__":
    main()
