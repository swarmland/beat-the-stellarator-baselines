"""Replay short mixtures and a constrained well repair in the lower MHD gap."""
import argparse
import hashlib
from importlib.metadata import version
import json
import math
import time

from interpolate import ROOT, SurfaceRZFourier, forward_model, interpolate, problems

PREVIOUS = {
    "all-strict-confirmation.json": "2ea00e41a3badfe672c991264ca4a76a63d8505c7b91f8264fcf3fee7e343910",
    "strict-gap-confirmation.json": "25b617b7793eb2a31cb829f0f5f61775928b3e629862aaf9226c903bf2f44e0a",
    "anchor-selection-confirmation.json": "ee9e0c10b603850730e8dd41115178a357627ca6b2676eb5976861a4b65ad283",
}


def reference(filename):
    raw = (ROOT / "evidence" / filename).read_bytes()
    if hashlib.sha256(raw).hexdigest() != PREVIOUS[filename]:
        raise ValueError(f"Unexpected checksum for {filename}")
    return json.loads(raw)


def candidate(parents, trial):
    start = trial["from_index"]
    shape = interpolate(parents, start, 1 - start, trial["fraction"])
    amplitude = trial["amplitude"]
    shape.r_cos[1, 4] -= amplitude
    shape.r_cos[2, 4] -= amplitude
    shape.z_sin[2, 4] += amplitude
    for name, row, column, delta in trial["edits"]:
        getattr(shape, name)[row, column] += delta
    return shape


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trial", help="Replay one trial ID from lower-gap-trials.json")
    args = parser.parse_args()
    seven = reference("all-strict-confirmation.json")
    nine = reference("strict-gap-confirmation.json")
    anchor = reference("anchor-selection-confirmation.json")
    boundaries = [SurfaceRZFourier.model_validate(b) for b in seven["boundaries"] + nine["additions"]]
    trials = json.loads((ROOT / "evidence/lower-gap-trials.json").read_text())
    evaluator = problems.MHDStableQIStellarator()
    if args.trial is not None:
        trial = next((t for t in trials if t["trial_id"] == args.trial), None)
        if trial is None:
            parser.error(f"unknown trial ID {args.trial}")
        settings = forward_model.ConstellarationSettings.default_high_fidelity()
        metrics, _ = forward_model.forward_model(candidate(boundaries, trial), settings=settings)
        print(json.dumps(dict(
            trial=trial, objectives=evaluator.get_objectives(metrics),
            violation=evaluator.compute_feasibility(metrics),
            constraints=dict(absolute_edge_transform=abs(metrics.edge_rotational_transform_over_n_field_periods),
                             log10_qi=math.log10(metrics.qi), mirror_ratio=metrics.edge_magnetic_mirror_ratio,
                             flux_compression=metrics.flux_compression_in_regions_of_bad_curvature,
                             vacuum_well=metrics.vacuum_well),
        ), indent=2))
        return

    selected = [t for t in trials if t["violation"] == 0 and t["constraints"]["vacuum_well"] > 0]
    additions = [candidate(boundaries, t) for t in selected]
    full_set = boundaries + additions
    start = time.monotonic()
    result = evaluator.evaluate(full_set)
    previous_score = nine["result"]["score"]
    tolerance_assisted_score = anchor["result"]["score"]
    print(json.dumps(dict(
        evaluator_version=version("constellaration"), result=result.model_dump(),
        boundaries=[json.loads(b.model_dump_json()) for b in full_set],
        published_score=nine["published_score"], previous_score=previous_score,
        tolerance_assisted_score=tolerance_assisted_score,
        selected=[t["trial_id"] for t in selected], trials=trials,
        scoring_seconds=time.monotonic() - start,
    ), indent=2))
    if len(full_set) != 12 or any(result.feasibility):
        raise SystemExit("Expected twelve boundaries with zero normalized violation")
    if result.score <= max(previous_score, tolerance_assisted_score):
        raise SystemExit("Lower-gap extension did not beat both previous fronts")
    expected = nine["result"]["objectives"] + [t["objectives"] for t in selected]
    for actual, prior in zip(result.objectives, expected, strict=True):
        for (value, direction), (reference_value, minimize) in zip(actual, prior, strict=True):
            if direction != minimize or abs(value - reference_value) > 1e-5:
                raise SystemExit("The full-set replay did not reproduce the measured objectives")


if __name__ == "__main__":
    main()
