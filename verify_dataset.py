"""Replay checked-in Fourier boundaries with the published ConStellaration evaluator."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
from importlib.metadata import version
import json
import math
from pathlib import Path
import time

ROOT = Path(__file__).resolve().parent / "dataset"
EVALUATORS = {
    "geometrical": "GeometricalProblem",
    "simple_to_build": "SimpleToBuildQIStellarator",
    "mhd_stable": "MHDStableQIStellarator",
}
REPLAY_ABSOLUTE_TOLERANCE = 1e-5


def load_dataset(directory):
    manifest = json.loads((directory / "manifest.json").read_text())
    if manifest["schema_version"] != 1 or set(manifest["benchmarks"]) != EVALUATORS.keys():
        raise ValueError("Unsupported manifest schema or benchmark list")
    if version("constellaration") != manifest["constellaration"]:
        raise ValueError(f"Install ConStellaration {manifest['constellaration']} to verify the dataset")

    entries = []
    for name, metadata in manifest["benchmarks"].items():
        raw = (directory / metadata["file"]).read_bytes()
        if hashlib.sha256(raw).hexdigest() != metadata["sha256"]:
            raise ValueError(f"{name}: boundary file checksum mismatch")
        boundaries = json.loads(raw)
        if not isinstance(boundaries, list) or not boundaries or len(boundaries) != metadata["count"]:
            raise ValueError(f"{name}: unexpected number of boundaries")
        if name != "mhd_stable" and len(boundaries) != 1:
            raise ValueError(f"{name}: a single-objective submission must have one boundary")
        entries.append((name, metadata, boundaries))
    return manifest, entries


def check_result(name, metadata, score, objectives, violations):
    if len(violations) != metadata["count"] or any(v != 0 for v in violations):
        raise ValueError(f"{name}: nonzero or missing normalized violation")
    if not score > metadata["published_score"]:
        raise ValueError(f"{name}: score does not beat the published reference")
    if not math.isclose(score, metadata["expected_score"], rel_tol=0, abs_tol=REPLAY_ABSOLUTE_TOLERANCE):
        raise ValueError(f"{name}: score did not reproduce the recorded value")
    for actual, expected in zip(objectives, metadata["expected_objectives"], strict=True):
        for (value, minimize), (reference, direction) in zip(actual, expected, strict=True):
            if minimize != direction or not math.isclose(
                value, reference, rel_tol=0, abs_tol=REPLAY_ABSOLUTE_TOLERANCE
            ):
                raise ValueError(f"{name}: objective did not reproduce the recorded value")


def verify_entry(entry):
    from constellaration import problems
    from constellaration.geometry.surface_rz_fourier import SurfaceRZFourier

    name, metadata, data = entry
    boundaries = [SurfaceRZFourier.model_validate(record) for record in data]
    evaluator = getattr(problems, EVALUATORS[name])()
    start = time.monotonic()
    if name == "mhd_stable":
        result = evaluator.evaluate(boundaries)
        objectives, violations = result.objectives, result.feasibility
    else:
        result = evaluator.evaluate(boundaries[0])
        objectives = [[(result.objective, result.minimize_objective)]]
        violations = [result.feasibility]
    elapsed = time.monotonic() - start
    check_result(name, metadata, result.score, objectives, violations)
    return {
        "benchmark": name,
        "published_source": metadata["published_source"],
        "published_score": metadata["published_score"],
        "expected_score": metadata["expected_score"],
        "score": result.score,
        "relative_gain": result.score / metadata["published_score"] - 1,
        "objectives": objectives,
        "normalized_violations": violations,
        "scoring_seconds": elapsed,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, choices=(1, 2, 3), default=1)
    parser.add_argument("--dataset", type=Path, default=ROOT, help="Portable dataset directory")
    args = parser.parse_args()
    manifest, entries = load_dataset(args.dataset)
    if args.jobs == 1:
        results = list(map(verify_entry, entries))
    else:
        with ProcessPoolExecutor(max_workers=args.jobs) as pool:
            results = list(pool.map(verify_entry, entries))
    print(json.dumps({"constellaration": manifest["constellaration"], "results": results}, indent=2))


if __name__ == "__main__":
    main()
