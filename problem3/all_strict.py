"""Replay a seven-boundary MHD set that requires nominal feasibility for every member."""
import argparse
import hashlib
import json
import time

from interpolate import ROOT, SHA256, SurfaceRZFourier, forward_model, interpolate, problems
import numpy as np

WELL_FRACTIONS = (0.025, 0.05, 0.10)


def checks_for_members(design, result):
    evidence = ROOT / "evidence"
    parent_checks = json.loads((evidence / "all-strict-trials.json").read_text())
    original = next(t for t in parent_checks if t["parent"] == 1 and t["amplitude"] == 0)
    repairs = [parent_checks[i] for i in design["selected_trials"]]
    well_checks = json.loads((evidence / "well-trials.json").read_text())
    mixtures = [
        {**t["constraints"], "objectives": t["objectives"], "violation": t["violation"],
         "mixture": t["mixture"]}
        for t in well_checks if t["mixture"][2] in WELL_FRACTIONS
    ]
    midpoint = json.loads((evidence / "repaired-midpoint.json").read_text())
    members = [original, *repairs, *mixtures, midpoint]
    for check, objectives in zip(members, result.objectives, strict=True):
        if check["violation"] != 0 or check["vacuum_well"] <= 0:
            raise ValueError("Individual evidence failed the nominal feasibility check")
        for (recorded, direction), (replay, minimize) in zip(check["objectives"], objectives, strict=True):
            if direction != minimize or abs(recorded - replay) > 1e-5:
                raise ValueError("A member did not reproduce the individual objective pair")
    return members


def shifted(shape, amplitude):
    shape = shape.model_copy(deep=True)
    shape.r_cos[1, 4] -= amplitude
    shape.r_cos[2, 4] -= amplitude
    shape.z_sin[2, 4] += amplitude
    return shape


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("score", "trial"))
    parser.add_argument("--index", type=int)
    args = parser.parse_args()
    raw = (ROOT / "reference.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("Unexpected archive checksum")
    archive = json.loads(raw)
    parents = [SurfaceRZFourier.model_validate_json(s) for s in json.loads(archive["boundary_json"])]
    design = json.loads((ROOT / "all-strict-design.json").read_text())
    problem = problems.MHDStableQIStellarator()
    if args.mode == "trial":
        if args.index is None or not 0 <= args.index < len(design["trials"]):
            parser.error("trial requires a valid --index")
        i, amplitude = design["trials"][args.index]
        m, _ = forward_model.forward_model(shifted(parents[i], amplitude), settings=forward_model.ConstellarationSettings.default_high_fidelity())
        report = dict(parent=i, amplitude=amplitude, objectives=problem.get_objectives(m),
                      violation=problem.compute_feasibility(m), vacuum_well=m.vacuum_well,
                      absolute_edge_transform=abs(m.edge_rotational_transform_over_n_field_periods),
                      log10_qi=np.log10(m.qi), mirror_ratio=m.edge_magnetic_mirror_ratio,
                      flux_compression=m.flux_compression_in_regions_of_bad_curvature)
    else:
        boundaries = [parents[1]]
        for index in design["selected_trials"]:
            parent, amplitude = design["trials"][index]
            boundaries.append(shifted(parents[parent], amplitude))
        boundaries.extend(interpolate(parents, 1, 3, f) for f in WELL_FRACTIONS)
        boundaries.append(shifted(interpolate(parents, 1, 3, 0.5), 0.0008))
        start = time.monotonic()
        result = problem.evaluate(boundaries)
        report = dict(archive_score=archive["score"], result=result.model_dump(),
                      relative_gain=result.score / archive["score"] - 1,
                      scoring_seconds=time.monotonic()-start,
                      boundaries=[json.loads(b.model_dump_json()) for b in boundaries],
                      member_checks=checks_for_members(design, result))
    print(json.dumps(report, indent=2))
    if args.mode == "score" and (any(result.feasibility) or result.score <= archive["score"]):
        raise SystemExit("At least one nominal feasibility or published hypervolume comparison failed")


if __name__ == "__main__":
    main()
