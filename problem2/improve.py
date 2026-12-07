"""Apply the successful coordinate step and compare both shapes at leaderboard fidelity."""
import argparse
import json
from replay import evaluate, load_reference


ORIGINAL_STEP = -0.00005


def perturb(boundary, step):
    candidate = boundary.model_copy(deep=True)
    candidate.r_cos[1, candidate.r_cos.shape[1] // 2] += step
    return candidate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--both-signs", action="store_true",
                        help="Also replay the positive step and report its constraints")
    args = parser.parse_args()
    reference, baseline = load_reference()
    candidate = perturb(baseline, ORIGINAL_STEP)
    before = evaluate(baseline)
    after = evaluate(candidate)
    delta = after["result"]["score"] - before["result"]["score"]
    report = {
        "baseline": before, "candidate": after, "score_delta": delta,
        "constraint_deltas": {
            name: value - before["constraints"][name] for name, value in after["constraints"].items()
        },
        "candidate_boundary": json.loads(candidate.model_dump_json()),
    }
    if args.both_signs:
        positive = perturb(baseline, 0.00005)
        report["steps"] = {"candidate": ORIGINAL_STEP, "positive_trial": 0.00005}
        report["positive_trial"] = evaluate(positive)
        report["positive_trial_boundary"] = json.loads(positive.model_dump_json())
    print(json.dumps(report, indent=2))
    if not (before["feasible"] and after["feasible"] and delta > 0
            and after["result"]["score"] > reference["score"]):
        raise SystemExit("Candidate did not beat both feasible baseline scores")


if __name__ == "__main__":
    main()
