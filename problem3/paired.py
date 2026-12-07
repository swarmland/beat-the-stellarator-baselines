"""Evaluate both radial perturbations together using the published set scorer."""
from importlib.metadata import version
import json
from pathlib import Path
import time

from constellaration import problems

from front import SHA256, SOURCE, load_reference


def main():
    reference, boundaries = load_reference()
    signed_steps = [0.00005, -0.00005]
    for step in signed_steps:
        boundary = boundaries[1].model_copy(deep=True)
        boundary.r_cos[1, boundary.r_cos.shape[1] // 2] += step
        boundaries.append(boundary)

    problem = problems.MHDStableQIStellarator()
    start = time.monotonic()
    result = problem.evaluate(boundaries)
    five_point = json.loads((Path(__file__).parent / "evidence" / "extended.json").read_text())
    prior = five_point["result"]
    if len(result.objectives) != 6 or len(result.feasibility) != 6:
        raise ValueError("Expected six evaluated boundaries")
    for actual, expected in zip(result.objectives[:5], prior["objectives"], strict=True):
        for (value, minimize), (previous, direction) in zip(actual, expected, strict=True):
            if minimize != direction or abs(value - previous) > 1e-4:
                raise ValueError("The five-point reference objectives did not reproduce")
    if max(abs(a - b) for a, b in zip(result.feasibility[:5], prior["feasibility"], strict=True)) > 1e-6:
        raise ValueError("The five-point reference violations did not reproduce")
    gain = result.score - prior["score"]
    print(json.dumps({
        "source": SOURCE, "reference_sha256": SHA256, "evaluator_version": version("constellaration"), "parent_index": 1, "signed_steps": signed_steps,
        "scoring_seconds": time.monotonic() - start, "result": result.model_dump(),
        "archived_score": reference["score"], "five_point_score": prior["score"],
        "gain_over_five": gain,
        "added_boundaries": [json.loads(b.model_dump_json()) for b in boundaries[-2:]],
    }, indent=2))
    if max(result.feasibility[-2:]) > problems._DEFAULT_RELATIVE_TOLERANCE:
        raise SystemExit("An added boundary exceeds the official tolerance")
    if min(gain, result.score - reference["score"]) <= 1e-4:
        raise SystemExit("The six-point gain did not exceed the replay tolerance")


if __name__ == "__main__":
    main()
