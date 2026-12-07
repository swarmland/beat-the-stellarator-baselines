"""Replay either the published MHD-stable Pareto front or its deterministic extension."""
import argparse
import hashlib
import json
import math
import time
from pathlib import Path

from constellaration import forward_model, problems
from constellaration.geometry.surface_rz_fourier import SurfaceRZFourier

SOURCE = (
    "https://huggingface.co/datasets/proxima-fusion/constellaration-bench-results/"
    "resolve/987d91f5785e62e6dc9f26561d5b3878dd3c0dcd/mhd_stable/"
    "2025-07-02T07-38-21.817193_mhd_stable_results.json"
)
SHA256 = "39a7f5052e640c01eee4a38e60bb667e155b607418b573acaffa49f8ca67bcbd"


def load_reference():
    raw = Path(__file__).with_name("reference.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("Reference record checksum mismatch")
    reference = json.loads(raw)
    boundaries = [
        SurfaceRZFourier.model_validate_json(item) for item in json.loads(reference["boundary_json"])
    ]
    return reference, boundaries


def replay(mode):
    reference, boundaries = load_reference()
    if mode == "extended":
        candidate = boundaries[1].model_copy(deep=True)
        candidate.r_cos[1, candidate.r_cos.shape[1] // 2] += 0.00005
        boundaries.append(candidate)

    problem = problems.MHDStableQIStellarator()
    start = time.monotonic()
    result = problem.evaluate(boundaries)
    archived_objectives = json.loads(reference["objectives"])
    objective_deltas = [
        [actual[0] - original[0] for actual, original in zip(point, archived_point, strict=True)]
        for point, archived_point in zip(result.objectives[:4], archived_objectives, strict=True)
    ]
    violation_deltas = [
        value - original for value, original in
        zip(result.feasibility[:4], json.loads(reference["feasibilities"]), strict=True)
    ]
    report = {
        "mode": mode, "source": SOURCE, "sha256": SHA256,
        "scoring_seconds": time.monotonic() - start, "result": result.model_dump(),
        "reference_objective_deltas": objective_deltas, "reference_violation_deltas": violation_deltas,
        "score_delta_from_archive": result.score - reference["score"],
    }
    if mode == "extended":
        metrics, _ = forward_model.forward_model(
            candidate, settings=forward_model.ConstellarationSettings.default_high_fidelity()
        )
        report["candidate_feasible"] = problem.is_feasible(metrics)
        report["candidate_constraints"] = {
            "edge_rotational_transform_over_n_field_periods": metrics.edge_rotational_transform_over_n_field_periods,
            "log10_qi": math.log10(metrics.qi),
            "edge_magnetic_mirror_ratio": metrics.edge_magnetic_mirror_ratio,
            "flux_compression_in_regions_of_bad_curvature": metrics.flux_compression_in_regions_of_bad_curvature,
            "vacuum_well": metrics.vacuum_well,
        }
        report["candidate_boundary"] = json.loads(candidate.model_dump_json())
    return report


def check_replay(report):
    mode = report["mode"]
    objective_deltas = report["reference_objective_deltas"]
    violation_deltas = report["reference_violation_deltas"]
    if max(abs(v) for point in objective_deltas for v in point) > 1e-4 or max(map(abs, violation_deltas)) > 1e-6:
        raise SystemExit("Reference point comparison failed")
    if mode == "baseline" and abs(report["score_delta_from_archive"]) > 1e-4:
        raise SystemExit("Reference hypervolume comparison failed")
    if mode == "extended" and not (report["candidate_feasible"] and report["score_delta_from_archive"] > 1e-4):
        raise SystemExit("Feasible hypervolume gain did not exceed the reference replay tolerance")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["baseline", "extended", "compare"])
    mode = parser.parse_args().mode
    if mode != "compare":
        report = replay(mode)
        print(json.dumps(report, indent=2))
        check_replay(report)
        return

    baseline = replay("baseline")
    extended = replay("extended")
    gain = extended["result"]["score"] - baseline["result"]["score"]
    tolerance = problems._DEFAULT_RELATIVE_TOLERANCE
    print(json.dumps({
        "baseline": baseline, "extended": extended, "gain_over_replay": gain,
        "official_feasibility_tolerance": tolerance,
        "archived_boundary_indices_excluded": [
            i for i, v in enumerate(baseline["result"]["feasibility"]) if v > tolerance
        ],
        "archived_boundary_indices_using_tolerance": [
            i for i, v in enumerate(baseline["result"]["feasibility"]) if 0 < v <= tolerance
        ],
    }, indent=2))
    check_replay(baseline)
    check_replay(extended)
    if gain <= 1e-4:
        raise SystemExit("Hypervolume gain did not exceed the fresh replay tolerance")


if __name__ == "__main__":
    main()
