"""Score Proxima Fusion's archived geometric baseline with the leaderboard evaluator."""
import hashlib
import json
import math
import time
from pathlib import Path

from constellaration import forward_model, problems
from constellaration.geometry.surface_rz_fourier import SurfaceRZFourier

SOURCE = (
    "https://huggingface.co/datasets/proxima-fusion/constellaration-bench-results/"
    "resolve/987d91f5785e62e6dc9f26561d5b3878dd3c0dcd/geometrical/"
    "2025-07-02T06-59-39.077726_geometrical_results.json"
)
SHA256 = "99449a115231e70d3b4c6a45df53d64d55a9f5bff304bd2b412f3ddea7b38c0d"


def load_reference():
    raw = Path(__file__).with_name("reference.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("Reference record checksum mismatch")
    reference = json.loads(raw)
    boundary = SurfaceRZFourier.model_validate_json(reference["boundary_json"])
    return reference, boundary


def evaluate(boundary):
    problem = problems.GeometricalProblem()
    start = time.monotonic()
    result = problem.evaluate(boundary)
    score_seconds = time.monotonic() - start
    # The public score result exposes only the aggregate violation. Run the
    # same high-fidelity forward model again to report the underlying metrics.
    settings = forward_model.ConstellarationSettings.default_high_fidelity_skip_qi()
    metrics, _ = forward_model.forward_model(boundary, settings=settings)
    return {
        "scoring_seconds": score_seconds, "total_seconds": time.monotonic() - start,
        "result": result.model_dump(), "feasible": problem.is_feasible(metrics),
        "constraints": {key: getattr(metrics, key) for key in (
            "aspect_ratio", "average_triangularity", "edge_rotational_transform_over_n_field_periods"
        )},
    }


def main():
    reference, boundary = load_reference()
    report = evaluate(boundary)
    result = report["result"]
    differences = {key: result[key] - reference[key] for key in ("objective", "feasibility", "score")}
    archive_tolerances = {"objective": 1e-6, "feasibility": 1e-6, "score": 0.00005 / 9}
    print(json.dumps(dict(report, reference=SOURCE, sha256=SHA256, difference_from_archive=differences,
                          archive_absolute_tolerances=archive_tolerances), indent=2))
    # Match Table 4 within half of the last reported decimal place.
    if not (report["feasible"]
            and math.isclose(result["objective"], 1.27, abs_tol=0.005)
            and math.isclose(result["feasibility"], 0.0002, abs_tol=0.00005)
            and all(abs(delta) <= archive_tolerances[key] for key, delta in differences.items())):
        raise SystemExit("Reference comparison failed")


if __name__ == "__main__":
    main()
