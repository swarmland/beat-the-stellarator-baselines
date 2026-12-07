"""Replay the published simple-to-build QI boundary at leaderboard fidelity."""
import hashlib
import json
import math
import time
from pathlib import Path

from constellaration import forward_model, problems
from constellaration.geometry.surface_rz_fourier import SurfaceRZFourier

SOURCE = (
    "https://huggingface.co/datasets/proxima-fusion/constellaration-bench-results/"
    "resolve/987d91f5785e62e6dc9f26561d5b3878dd3c0dcd/simple_to_build/"
    "2025-07-01T19-59-48.038381_simple_to_build_results.json"
)
SHA256 = "c0d5c151af8e9da214bfeea7b44bb7abf26ecfae9115c0ad95fa28453da192aa"


def load_reference():
    raw = Path(__file__).with_name("reference.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("Reference record checksum mismatch")
    reference = json.loads(raw)
    return reference, SurfaceRZFourier.model_validate_json(reference["boundary_json"])


def evaluate(boundary):
    problem = problems.SimpleToBuildQIStellarator()
    start = time.monotonic()
    result = problem.evaluate(boundary)
    scoring_seconds = time.monotonic() - start
    metrics, _ = forward_model.forward_model(
        boundary, settings=forward_model.ConstellarationSettings.default_high_fidelity()
    )
    return {
        "scoring_seconds": scoring_seconds,
        "total_seconds": time.monotonic() - start,
        "result": result.model_dump(),
        "feasible": problem.is_feasible(metrics),
        "constraints": {
            "aspect_ratio": metrics.aspect_ratio,
            "edge_rotational_transform_over_n_field_periods": metrics.edge_rotational_transform_over_n_field_periods,
            "log10_qi": math.log10(metrics.qi),
            "edge_magnetic_mirror_ratio": metrics.edge_magnetic_mirror_ratio,
            "max_elongation": metrics.max_elongation,
        },
    }


def main():
    reference, boundary = load_reference()
    report = evaluate(boundary)
    report["reference"] = SOURCE
    report["boundary_sha256_including_record"] = SHA256
    report["boundary"] = json.loads(boundary.model_dump_json())
    report["difference_from_archive"] = {
        key: report["result"][key] - reference[key] for key in ("objective", "score", "feasibility")
    }
    archive_tolerances = {"objective": 1e-5, "score": 1e-6, "feasibility": 1e-6}
    report["archive_absolute_tolerances"] = archive_tolerances
    report["relies_on_official_tolerance"] = (
        report["feasible"] and report["result"]["feasibility"] > 0
    )
    print(json.dumps(report, indent=2))
    if not (report["feasible"]
            and abs(report["result"]["objective"] - 8.61) < 0.005
            and abs(report["result"]["feasibility"] - 0.009) < 0.0005
            and all(abs(delta) <= archive_tolerances[key]
                    for key, delta in report["difference_from_archive"].items())):
        raise SystemExit("Published baseline comparison failed")


if __name__ == "__main__":
    main()
