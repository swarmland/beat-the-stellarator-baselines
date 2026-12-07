"""Bridge objective-space gaps by interpolating compatible archived Fourier boundaries."""
import argparse
import hashlib
import json
import time
from pathlib import Path

import numpy as np
from constellaration import forward_model, problems
from constellaration.geometry.surface_rz_fourier import SurfaceRZFourier

from front import SHA256

ROOT = Path(__file__).parent
TRIALS = ((1, 3, .25), (1, 3, .5), (1, 3, .75), (1, 2, .25), (1, 2, .5), (2, 0, .25))


STRICT_TRIALS = tuple((1, 3, t) for t in (0.025, 0.05, 0.10, 0.15))


def dominates(first, second):
    first = [value if minimize else -value for value, minimize in first]
    second = [value if minimize else -value for value, minimize in second]
    pairs = list(zip(first, second, strict=True))
    return all(a <= b for a, b in pairs) and any(a < b for a, b in pairs)


def interpolate(parents, i, j, fraction):
    first, second = parents[i], parents[j]
    if first.n_field_periods != second.n_field_periods or not (
        first.is_stellarator_symmetric and second.is_stellarator_symmetric
    ):
        raise ValueError("Expected compatible stellarator-symmetric parents")
    candidate = first.model_copy(deep=True)
    for name in ("r_cos", "z_sin"):
        left, right = getattr(first, name), getattr(second, name)
        if left.shape != right.shape:
            raise ValueError("Mismatched coefficient arrays")
        setattr(candidate, name, (1 - fraction) * left + fraction * right)
    return candidate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("trial", "score"))
    parser.add_argument("--index", type=int, choices=range(len(TRIALS)))
    parser.add_argument("--positive-well", action="store_true", help="Require strictly positive well and zero violation for additions")
    args = parser.parse_args()
    specs = STRICT_TRIALS if args.positive_well else TRIALS
    raw = (ROOT / "reference.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("Reference checksum mismatch")
    archive = json.loads(raw)
    parents = [SurfaceRZFourier.model_validate_json(s) for s in json.loads(archive["boundary_json"])]
    problem = problems.MHDStableQIStellarator()
    start = time.monotonic()
    if args.mode == "trial":
        if args.index is None:
            parser.error("trial requires --index")
        if args.index >= len(specs):
            parser.error("index outside the selected trial series")
        spec = specs[args.index]
        shape = interpolate(parents, *spec)
        m, _ = forward_model.forward_model(shape, settings=forward_model.ConstellarationSettings.default_high_fidelity())
        print(json.dumps({
            "index": args.index, "mixture": spec, "objectives": problem.get_objectives(m),
            "violation": problem.compute_feasibility(m), "feasible": problem.is_feasible(m),
            "constraints": {
                "absolute_edge_transform_per_period": abs(m.edge_rotational_transform_over_n_field_periods),
                "log10_qi": np.log10(m.qi), "edge_mirror_ratio": m.edge_magnetic_mirror_ratio,
                "flux_compression": m.flux_compression_in_regions_of_bad_curvature,
                "vacuum_well": m.vacuum_well,
            }, "seconds": time.monotonic() - start,
        }, indent=2))
        return

    filename = "well-trials.json" if args.positive_well else "interpolation-trials.json"
    trials = json.loads((ROOT / "evidence" / filename).read_text())
    if [tuple(t["mixture"]) for t in trials] != list(specs):
        raise ValueError("Trial evidence disagrees with configured mixtures")
    eligible = [t for t in trials if t["feasible"]]
    if args.positive_well:
        eligible = [t for t in eligible if t["violation"] == 0 and t["constraints"]["vacuum_well"] > 0]
    archive_objectives = json.loads(archive["objectives"])
    archive_violations = json.loads(archive["feasibilities"])
    feasible_objectives = [
        obj for obj, violation in zip(archive_objectives, archive_violations, strict=True)
        if violation <= problems._DEFAULT_RELATIVE_TOLERANCE
    ] + [t["objectives"] for t in eligible]
    chosen = [
        t["mixture"] for t in eligible
        if not any(dominates(obj, t["objectives"]) for obj in feasible_objectives)
    ]
    additions = [interpolate(parents, *spec) for spec in chosen]
    result = problem.evaluate(parents + additions)
    gain = result.score / archive["score"] - 1
    output = {
        "selected_mixtures": chosen, "archived_score": archive["score"],
        "result": result.model_dump(), "relative_gain": gain,
        "screening": [
            {"mixture": t["mixture"], "selected": t["mixture"] in chosen,
             "objectives": t["objectives"], "violation": t["violation"],
             "vacuum_well": t["constraints"]["vacuum_well"]}
            for t in trials
        ],
        "added_boundaries": [json.loads(x.model_dump_json()) for x in additions],
        "scoring_seconds": time.monotonic() - start,
    }
    if args.positive_well:
        archived_violations = result.feasibility[:len(parents)]
        tolerance = problems._DEFAULT_RELATIVE_TOLERANCE
        assisted = json.loads((ROOT / "evidence/interpolated-front.json").read_text())
        assisted_score = assisted["result"]["score"]
        output.update(
            tolerance_assisted_score=assisted_score,
            difference_from_tolerance_assisted_score=result.score - assisted_score,
            archived_members_using_tolerance=[i for i, v in enumerate(archived_violations) if 0 < v <= tolerance],
            archived_members_excluded=[i for i, v in enumerate(archived_violations) if v > tolerance],
        )
    print(json.dumps(output, indent=2))
    if args.positive_well:
        if not additions or any(result.feasibility[len(parents):]) or gain <= 0:
            raise SystemExit("Zero-violation or positive-gain check failed")
    elif not additions or max(result.feasibility[len(parents):]) > problems._DEFAULT_RELATIVE_TOLERANCE or gain < .01:
        raise SystemExit("Feasibility or one-percent gain check failed")


if __name__ == "__main__":
    main()
