"""Screen midpoint perturbations and officially score a set with a repaired midpoint."""
import argparse
import hashlib
import json
import math

from interpolate import ROOT, SHA256, SurfaceRZFourier, forward_model, interpolate, problems


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("trial", "score"))
    parser.add_argument("--index", type=int)
    args = parser.parse_args()
    raw = (ROOT / "reference.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("Unexpected archive checksum")
    archive = json.loads(raw)
    parents = [SurfaceRZFourier.model_validate_json(s) for s in json.loads(archive["boundary_json"])]
    design = json.loads((ROOT / "repair-design.json").read_text())
    index = design["selected"] if args.mode == "score" else args.index
    if index is None or not 0 <= index < len(design["trials"]):
        parser.error("trial requires a valid --index")
    candidate = interpolate(parents, 1, 3, 0.5)
    for name, row, column, delta in design["trials"][index]:
        getattr(candidate, name)[row, column] += delta
    problem = problems.MHDStableQIStellarator()
    if args.mode == "trial":
        metrics, _ = forward_model.forward_model(candidate, settings=forward_model.ConstellarationSettings.default_high_fidelity())
        report = dict(objectives=problem.get_objectives(metrics), violation=problem.compute_feasibility(metrics),
                      vacuum_well=metrics.vacuum_well, absolute_edge_transform=abs(metrics.edge_rotational_transform_over_n_field_periods),
                      log10_qi=math.log10(metrics.qi), mirror_ratio=metrics.edge_magnetic_mirror_ratio,
                      flux_compression=metrics.flux_compression_in_regions_of_bad_curvature)
    else:
        prior = json.loads((ROOT / "evidence/well-front.json").read_text())
        additions = [interpolate(parents, *spec) for spec in prior["selected_mixtures"]]
        result = problem.evaluate(parents + additions + [candidate])
        report = dict(result=result.model_dump(), archive_score=archive["score"],
                      positive_well_set_score=prior["result"]["score"], boundary=json.loads(candidate.model_dump_json()))
    print(json.dumps(report, indent=2))
    if args.mode == "score" and (any(result.feasibility[len(parents):]) or result.score <= prior["result"]["score"]):
        raise SystemExit("The new set failed the zero-violation or hypervolume comparison")


if __name__ == "__main__":
    main()
