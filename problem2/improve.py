"""Apply the successful coordinate step and compare both shapes at leaderboard fidelity."""
import json
from replay import evaluate, load_reference

reference, baseline = load_reference()
candidate = baseline.model_copy(deep=True)
candidate.r_cos[1, candidate.r_cos.shape[1] // 2] -= 0.00005
before = evaluate(baseline)
after = evaluate(candidate)
delta = after["result"]["score"] - before["result"]["score"]
print(json.dumps({
    "baseline": before, "candidate": after, "score_delta": delta,
    "constraint_deltas": {
        name: value - before["constraints"][name] for name, value in after["constraints"].items()
    },
    "candidate_boundary": json.loads(candidate.model_dump_json()),
}, indent=2))
if not (before["feasible"] and after["feasible"] and delta > 0
        and after["result"]["score"] > reference["score"]):
    raise SystemExit("Candidate did not beat both feasible baseline scores")
