"""Reconstruct the author-derived simple-to-build candidate and check strict feasibility."""
import argparse
import json
from pathlib import Path

from replay import evaluate, load_reference
from improve import ORIGINAL_STEP, perturb


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compare-prior", action="store_true",
                        help="Score the archive and original signed-step design in the same run")
    args = parser.parse_args()
    archive, baseline = load_reference()
    candidate = baseline.model_copy(deep=True)
    design = json.loads(Path(__file__).with_name("strict-design.json").read_text())
    for array, row, column, delta in design["coefficient_changes"]:
        getattr(candidate, array)[row, column] += delta
    report = evaluate(candidate)
    c = report["constraints"]
    slack = {
        "aspect_ratio": 10 - c["aspect_ratio"],
        "absolute_edge_transform_per_period": abs(c["edge_rotational_transform_over_n_field_periods"]) - 0.25,
        "log10_qi": -4 - c["log10_qi"],
        "edge_mirror_ratio": 0.2 - c["edge_magnetic_mirror_ratio"],
        "max_elongation": 5 - c["max_elongation"],
    }
    score = report["result"]["score"]
    comparison = {
        "archived_score": archive["score"], "candidate": report, "nominal_slack": slack,
        "relative_gain": score / archive["score"] - 1,
        "candidate_boundary": json.loads(candidate.model_dump_json()),
    }
    if args.compare_prior:
        archive_replay = evaluate(baseline)
        prior = perturb(baseline, ORIGINAL_STEP)
        prior_replay = evaluate(prior)
        comparison.update(
            archive_replay=archive_replay, prior_design=prior_replay,
            gain_over_prior=score - prior_replay["result"]["score"],
            prior_boundary=json.loads(prior.model_dump_json()),
        )
    print(json.dumps(comparison, indent=2))
    if not (report["feasible"] and report["result"]["feasibility"] == 0 and min(slack.values()) > 0):
        raise SystemExit("Candidate failed strict feasibility")
    if score <= archive["score"]:
        raise SystemExit("Candidate failed to improve on the published score")
    if args.compare_prior and score <= max(
        archive_replay["result"]["score"], prior_replay["result"]["score"]
    ):
        raise SystemExit("Candidate failed to improve on both earlier replayed scores")


if __name__ == "__main__":
    main()
