"""Score fixed radial step lengths and select the best strict-feasible improvement."""
from importlib.metadata import version
import json
from pathlib import Path

from strict import evaluate_scale


def main():
    reference = json.loads((Path(__file__).parent / "evidence/strict.json").read_text())
    scale_one = evaluate_scale(1)
    previous = scale_one["result"]["score"]
    if abs(previous - reference["result"]["score"]) > 1e-6:
        raise SystemExit("The scale-1 reference score did not reproduce")
    trials = []
    for scale in (2, 4, 8):
        trial = evaluate_scale(scale)
        trial["scale"] = scale
        trials.append(trial)

    eligible = [t for t in trials if t["feasible"] and t["result"]["feasibility"] == 0
                and min(t["margins"].values()) > 0]
    winner = max(eligible, key=lambda t: t["result"]["score"], default=None)
    selected = winner if winner and winner["result"]["score"] > previous else None
    print(json.dumps({
        "reference_score": previous,
        "reference_replay": scale_one,
        "evaluator_version": version("constellaration"),
        "selected_scale": selected["scale"] if selected else None,
        "gain_over_scale_one": selected["result"]["score"] - previous if selected else None,
        "trials": trials,
    }, indent=2))
    if selected is None:
        raise SystemExit("No strict-feasible trial improved on scale 1")


if __name__ == "__main__":
    main()
