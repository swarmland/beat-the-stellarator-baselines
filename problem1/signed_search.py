"""Replay a signed, single-coordinate search from the published geometric boundary."""
import json

from replay import evaluate, load_reference

STEPS = (0.0002, -0.0002, 0.0001, -0.0001)


def main():
    archive, baseline = load_reference()
    before = evaluate(baseline)
    baseline_score = before["result"]["score"]
    selected = None
    selected_boundary = None
    reports = []
    for step in STEPS:
        candidate = baseline.model_copy(deep=True)
        candidate.r_cos[1, 4] += step
        after = evaluate(candidate)
        score = after["result"]["score"]
        after.update(
            step=step,
            gain_over_replay=score - baseline_score,
            gain_over_archive=score - archive["score"],
            constraint_deltas={
                name: value - before["constraints"][name]
                for name, value in after["constraints"].items()
            },
        )
        reports.append(after)
        if selected is None and after["feasible"] and score > max(baseline_score, archive["score"]):
            selected = step
            selected_boundary = json.loads(candidate.model_dump_json())

    print(json.dumps({
        "archived_score": archive["score"],
        "baseline": before,
        "trials": reports,
        "selected_first_improving_step": selected,
        "selected_boundary": selected_boundary,
    }, indent=2))
    if not before["feasible"] or selected is None:
        raise SystemExit("The signed search did not reproduce a feasible improvement")


if __name__ == "__main__":
    main()
