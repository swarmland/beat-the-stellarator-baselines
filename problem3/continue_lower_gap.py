"""Regenerate the strict lower-gap continuation or remeasure a recorded trial."""
import argparse
import hashlib
import json
import math

from constellaration import forward_model, problems
from constellaration.geometry.surface_rz_fourier import SurfaceRZFourier

from lower_gap import candidate, ROOT

PRIOR_SHA256 = "f4bc36246bbb9da5f473491cf6a9e9bea0a1eeace3d375fc7ca8fe1fa72e9ba3"
ADDITION_COUNT = 10


def load_previous():
    raw = (ROOT / "evidence/lower-gap-front.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != PRIOR_SHA256:
        raise ValueError("Unexpected checksum for the prior twelve-boundary front")
    return json.loads(raw)


def screen_trial(parents, trial):
    settings = forward_model.ConstellarationSettings.default_high_fidelity()
    design = candidate(parents, trial)
    metrics, _ = forward_model.forward_model(design, settings=settings)
    evaluator = problems.MHDStableQIStellarator()
    return {
        "trial": trial["id"],
        "objectives": evaluator.get_objectives(metrics),
        "violation": evaluator.compute_feasibility(metrics),
        "constraints": {
            "absolute_edge_transform": abs(metrics.edge_rotational_transform_over_n_field_periods),
            "log10_qi": math.log10(metrics.qi),
            "mirror_ratio": metrics.edge_magnetic_mirror_ratio,
            "flux_compression": metrics.flux_compression_in_regions_of_bad_curvature,
            "vacuum_well": metrics.vacuum_well,
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trial", help="Remeasure one ID from the continuation screening log")
    args = parser.parse_args()
    prior = load_previous()
    parents = [SurfaceRZFourier.model_validate(record) for record in prior["boundaries"]]
    log = json.loads((ROOT / "evidence/lower-gap-continuation-trials.json").read_text())
    trials = {trial["id"]: trial for trial in log["trials"]}
    if args.trial is not None:
        if args.trial not in trials:
            parser.error(f"unknown trial {args.trial!r}")
        print(json.dumps(screen_trial(parents, trials[args.trial]), indent=2))
        return

    selected = [trials[trial] for trial in log["selected"]]
    if len(selected) != ADDITION_COUNT or any(
        t["violation"] != 0 or t["constraints"]["vacuum_well"] <= 0 for t in selected
    ):
        raise ValueError("Expected ten strictly feasible additions in the screening log")
    additions = [json.loads(candidate(parents, trial).model_dump_json()) for trial in selected]
    full_set = prior["boundaries"] + additions
    if len({json.dumps(record, sort_keys=True) for record in full_set}) != len(full_set):
        raise ValueError("The expanded front contains duplicate boundaries")
    print(json.dumps(full_set, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
