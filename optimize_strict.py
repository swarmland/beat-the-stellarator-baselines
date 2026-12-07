"""Generate improved strict benchmark submissions and write a verifiable portable dataset."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
from importlib.metadata import version
import json
import math
from pathlib import Path
import tempfile
import time

from constellaration import forward_model, problems
from constellaration.geometry.surface_rz_fourier import SurfaceRZFourier

from verify_dataset import ROOT, load_dataset

RECIPES = Path(__file__).resolve().parent / "problem3" / "optimizer-recipes.json"
SCALAR_SEARCH = {
    "geometrical": (
        problems.GeometricalProblem,
        (("r_cos", 2, 4, 0.00006), ("r_cos", 2, 5, -0.00004), ("r_cos", 1, 3, 0.00005)),
        (0.5, 1.0, 1.5, 2.0),
    ),
    "simple_to_build": (
        problems.SimpleToBuildQIStellarator,
        (("r_cos", 1, 4, -0.000006), ("z_sin", 1, 4, 0.00001)),
        (0.5, 1.0, 1.5, 2.0),
    ),
}
NOMINAL_MARGIN_REPAIRS = {
    "geometrical": (
        ("r_cos", 1, 4, 0.0012),
        ("r_cos", 0, 5, 4.2386195579043646e-5),
        ("r_cos", 1, 3, 0.0007156511538099759),
        ("r_cos", 1, 5, 0.0012),
        ("r_cos", 2, 3, -0.0012),
    ),
    "simple_to_build": (
        ("r_cos", 1, 4, 1.25e-5),
        ("r_cos", 1, 3, -1.1082959922975694e-5),
        ("r_cos", 0, 5, 3e-5),
    ),
}


def boundary_json(boundary):
    return json.loads(boundary.model_dump_json())


def edit_boundary(boundary, edits):
    result = boundary.model_copy(deep=True)
    for name, row, column, delta in edits:
        getattr(result, name)[row, column] += delta
    return result


def search_scalar(name, info, data):
    evaluator_type, direction, scales = SCALAR_SEARCH[name]
    evaluator = evaluator_type()
    incumbent = SurfaceRZFourier.model_validate(data[0])
    proposals = [
        dict(scale=scale, edits=[(array, row, col, delta * scale) for array, row, col, delta in direction])
        for scale in scales
    ]
    repair = NOMINAL_MARGIN_REPAIRS.get(name)
    if repair is not None:
        proposals.append(dict(scale=1.0, variant="nominal-margin-repair", edits=[
            *direction, *repair,
        ]))

    trials = []
    best = None
    for proposal in proposals:
        proposed = edit_boundary(incumbent, proposal["edits"])
        result = evaluator.evaluate(proposed)
        trial = dict(proposal, result=result.model_dump())
        trials.append(trial)
        if result.feasibility == 0 and result.score > info["expected_score"] and (
            best is None or result.score > best[1].score
        ):
            best = proposed, result, trial
    if best is None:
        raise ValueError(f"{name}: no generated design beats the incumbent with zero violation")
    boundary, result, selected = best
    audit = dict(selected_scale=selected["scale"], trials=trials, normalized_violations=[result.feasibility])
    if "variant" in selected:
        audit["selected_variant"] = selected["variant"]
    return [boundary_json(boundary)], result.score, [[(result.objective, result.minimize_objective)]], audit


def dominates(first, second):
    points = [(x if minimize else -x, y if minimize else -y)
              for (x, minimize), (y, _) in zip(first, second, strict=True)]
    return all(x <= y for x, y in points) and any(x < y for x, y in points)


def blend_mhd_boundary(first, second, fraction):
    if (first.n_field_periods != second.n_field_periods
            or not (first.is_stellarator_symmetric and second.is_stellarator_symmetric)):
        raise ValueError("Expected compatible stellarator-symmetric MHD parents")
    blend = first.model_copy(deep=True)
    for array in ("r_cos", "z_sin"):
        left, right = getattr(first, array), getattr(second, array)
        if left.shape != right.shape:
            raise ValueError("MHD parent Fourier arrays must have matching shapes")
        setattr(blend, array, (1 - fraction) * left + fraction * right)
    return blend


def search_mhd(info, data):
    parent_set = [SurfaceRZFourier.model_validate(record) for record in data]
    recipes = json.loads(RECIPES.read_text())
    evaluator = problems.MHDStableQIStellarator()
    settings = forward_model.ConstellarationSettings.default_high_fidelity()
    trials = []
    eligible = []
    for recipe in recipes:
        start = recipe["from_index"]
        end = recipe.get("to_index", 1 - start)
        blend = blend_mhd_boundary(parent_set[start], parent_set[end], recipe["fraction"])
        proposed = edit_boundary(blend, recipe["edits"])
        metrics, _ = forward_model.forward_model(proposed, settings=settings)
        violation = evaluator.compute_feasibility(metrics)
        objectives = evaluator.get_objectives(metrics)
        trial = dict(recipe, objectives=objectives, violation=violation, constraints={
            "absolute_edge_transform": abs(metrics.edge_rotational_transform_over_n_field_periods),
            "log10_qi": math.log10(metrics.qi), "mirror_ratio": metrics.edge_magnetic_mirror_ratio,
            "flux_compression": metrics.flux_compression_in_regions_of_bad_curvature,
            "vacuum_well": metrics.vacuum_well,
        })
        trials.append(trial)
        if violation == 0 and metrics.vacuum_well > 0:
            eligible.append((trial, proposed))

    possible = info["expected_objectives"] + [t["objectives"] for t, _ in eligible]
    retained = [(t, b) for t, b in eligible
                if not any(dominates(point, t["objectives"]) for point in possible)]
    if not retained:
        raise ValueError("mhd_stable: no strict nondominated additions")
    final_set = parent_set + [boundary for _, boundary in retained]
    result = evaluator.evaluate(final_set)
    if any(result.feasibility) or result.score <= info["expected_score"]:
        raise ValueError("mhd_stable: generated set failed the strict score comparison")
    return [boundary_json(b) for b in final_set], result.score, result.objectives, {
        "selected_recipes": [t["id"] for t, _ in retained],
        "trials": trials, "normalized_violations": result.feasibility,
    }


def optimize_entry(entry):
    name, info, data = entry
    start = time.monotonic()
    if name == "mhd_stable":
        boundaries, score, objectives, audit = search_mhd(info, data)
    else:
        boundaries, score, objectives, audit = search_scalar(name, info, data)
    audit.update(incumbent_score=info["expected_score"], candidate_score=score,
                 published_score=info["published_score"], elapsed_seconds=time.monotonic()-start)
    return name, boundaries, score, objectives, audit


def write_dataset(output, manifest, results):
    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as directory:
        staged = Path(directory) / output.name
        staged.mkdir()
        evidence = {"constellaration": version("constellaration"), "benchmarks": {}}
        for name, boundaries, score, objectives, audit in results:
            info = manifest["benchmarks"][name]
            data = (json.dumps(boundaries, indent=2, allow_nan=False) + "\n").encode()
            (staged / info["file"]).write_bytes(data)
            info.update(count=len(boundaries), sha256=hashlib.sha256(data).hexdigest(),
                        expected_score=score, expected_objectives=objectives)
            info["derivation_records"] = ["optimizer-audit.json", *info["derivation_records"]]
            evidence["benchmarks"][name] = audit
        (staged / "manifest.json").write_text(json.dumps(manifest, indent=2, allow_nan=False) + "\n")
        (staged / "optimizer-audit.json").write_text(json.dumps(evidence, indent=2, allow_nan=False) + "\n")
        staged.rename(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="New portable dataset directory")
    parser.add_argument("--jobs", type=int, choices=(1, 2, 3), default=1)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("choose a new output directory")
    manifest, entries = load_dataset(ROOT)
    if args.jobs == 1:
        outputs = list(map(optimize_entry, entries))
    else:
        with ProcessPoolExecutor(max_workers=args.jobs) as pool:
            outputs = list(pool.map(optimize_entry, entries))
    write_dataset(args.output, manifest, outputs)


if __name__ == "__main__":
    main()
