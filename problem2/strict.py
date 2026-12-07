"""Reconstruct the author-derived simple-to-build candidate and check strict feasibility."""
import json
from pathlib import Path

from replay import evaluate, load_reference


def main():
    archive, candidate = load_reference()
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
    print(json.dumps({
        "archived_score": archive["score"], "candidate": report, "nominal_slack": slack,
        "relative_gain": report["result"]["score"] / archive["score"] - 1,
        "candidate_boundary": json.loads(candidate.model_dump_json()),
    }, indent=2))
    if not (report["feasible"] and report["result"]["feasibility"] == 0 and min(slack.values()) > 0):
        raise SystemExit("Candidate failed strict feasibility")
    if report["result"]["score"] <= archive["score"]:
        raise SystemExit("Candidate failed to improve on the published score")


if __name__ == "__main__":
    main()
