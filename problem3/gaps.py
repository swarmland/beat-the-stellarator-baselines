"""Interpolate between verified strict MHD boundaries and evaluate the expanded set."""
import argparse
import hashlib
import json
import math
import time

from interpolate import ROOT, SurfaceRZFourier, forward_model, interpolate, problems

TRIALS = ((1, 0, .25), (1, 0, .50), (1, 0, .75), (5, 6, .5), (6, 2, .5))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("score", "trial"))
    parser.add_argument("--index", type=int, choices=range(len(TRIALS)))
    args = parser.parse_args()
    raw = (ROOT / "evidence/all-strict-front.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != "3a912ff00090c88739d43731ef4847dc39cce2bf073c065bce001cbd3d5e0df7":
        raise ValueError("Unexpected seven-boundary reference")
    prev = json.loads(raw)
    parents = [SurfaceRZFourier.model_validate(b) for b in prev["boundaries"]]
    problem = problems.MHDStableQIStellarator()
    if args.mode == "trial":
        if args.index is None:
            parser.error("trial requires --index")
        spec = TRIALS[args.index]
        boundary = interpolate(parents, *spec)
        m, _ = forward_model.forward_model(boundary, settings=forward_model.ConstellarationSettings.default_high_fidelity())
        output = dict(index=args.index, mixture=spec, objectives=problem.get_objectives(m),
                      violation=problem.compute_feasibility(m), vacuum_well=m.vacuum_well,
                      absolute_edge_transform=abs(m.edge_rotational_transform_over_n_field_periods),
                      log10_qi=math.log10(m.qi), mirror_ratio=m.edge_magnetic_mirror_ratio,
                      flux_compression=m.flux_compression_in_regions_of_bad_curvature)
    else:
        trials = json.loads((ROOT / "evidence/strict-gap-trials.json").read_text())
        if [tuple(t["mixture"]) for t in trials] != list(TRIALS):
            raise ValueError("Trial records disagree with the configured mixtures")
        accepted = [t for t in trials if t["violation"] == 0 and t["vacuum_well"] > 0]
        keep = [t["mixture"] for t in accepted]
        additions = [interpolate(parents, *spec) for spec in keep]
        start = time.monotonic()
        result = problem.evaluate(parents + additions)
        for trial, objectives in zip(accepted, result.objectives[len(parents):], strict=True):
            for (recorded, direction), (replay, minimize) in zip(trial["objectives"], objectives, strict=True):
                if direction != minimize or abs(recorded - replay) > 1e-5:
                    raise ValueError("A selected addition did not reproduce its screening objectives")
        output = dict(result=result.model_dump(), selected=keep, previous_score=prev["result"]["score"],
                      published_score=prev["archive_score"], additions=[json.loads(b.model_dump_json()) for b in additions],
                      gain_over_parent_set=result.score-prev["result"]["score"],
                      screening=trials, scoring_seconds=time.monotonic()-start)
    print(json.dumps(output, indent=2))
    if args.mode == "score" and (any(result.feasibility) or result.score <= prev["result"]["score"]):
        raise SystemExit("Strict feasibility or hypervolume comparison failed")


if __name__ == "__main__":
    main()
