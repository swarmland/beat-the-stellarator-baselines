"""Replay the geometric candidate with positive slack at every nominal limit."""
import argparse
import json
from replay import evaluate, load_reference

def evaluate_scale(scale):
    reference, boundary = load_reference()
    # Start from the single-coordinate improvement, then apply the six radial
    # corrections obtained from the local, high-fidelity sensitivity matrix.
    boundary.r_cos[1, 4] += 0.0002
    for row, col, delta in (
        (1, 4, 0.0003), (1, 5, 0.0003), (0, 5, 0.0003),
        (2, 5, -0.00012644096), (2, 4, 0.00002630707), (1, 3, 0.0003),
    ):
        boundary.r_cos[row, col] += scale * delta

    report = evaluate(boundary)
    metrics = report["constraints"]
    margins = {
        "aspect_ratio": 4.0 - metrics["aspect_ratio"],
        "average_triangularity": -0.5 - metrics["average_triangularity"],
        "edge_transform_per_period": abs(metrics["edge_rotational_transform_over_n_field_periods"]) - 0.3,
    }
    report.update(margins=margins, delta_from_archived_score=report["result"]["score"] - reference["score"],
                  candidate_boundary=json.loads(boundary.model_dump_json()))
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scale", type=int, default=1)
    parser.add_argument("--compare-baseline", action="store_true",
                        help="Replay the original boundary at the same fidelity")
    args = parser.parse_args()
    report = evaluate_scale(args.scale)
    result = report["result"]
    if args.compare_baseline:
        archive, boundary = load_reference()
        baseline = evaluate(boundary)
        report.update(
            archived_score=archive["score"],
            baseline_replay=baseline,
            delta_from_replayed_score=result["score"] - baseline["result"]["score"],
        )
    print(json.dumps(report, indent=2))
    if not (report["feasible"] and result["feasibility"] == 0
            and min(report["margins"].values()) > 0 and report["delta_from_archived_score"] > 0):
        raise SystemExit("Strict geometric comparison failed")
    if args.compare_baseline and (not baseline["feasible"] or report["delta_from_replayed_score"] <= 0):
        raise SystemExit("Candidate did not beat the feasible baseline replay")
