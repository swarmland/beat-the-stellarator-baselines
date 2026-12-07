"""Evaluate all three published references and their candidate designs."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from importlib.metadata import version
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
ARCHIVE_URL = (
    "https://huggingface.co/datasets/proxima-fusion/constellaration-bench-results/"
    "resolve/987d91f5785e62e6dc9f26561d5b3878dd3c0dcd/"
)


def run(*args):
    output = subprocess.check_output([sys.executable, *args], cwd=ROOT, text=True)
    return json.loads(output)


def compare(number):
    archived_members = {}
    if number == 1:
        baseline = run("problem1/replay.py")
        candidate = run("problem1/strict.py")
    elif number == 2:
        comparison = run("problem2/improve.py")
        baseline, candidate = comparison["baseline"], comparison["candidate"]
        candidate["boundary"] = comparison["candidate_boundary"]
        if not (abs(baseline["result"]["objective"] - 8.61) < 0.005
                and abs(baseline["result"]["feasibility"] - 0.009) < 0.0005):
            raise ValueError("Problem 2 reference lies outside published precision")
    else:
        comparison = run("problem3/front.py", "compare")
        baseline, candidate = comparison["baseline"], comparison["extended"]
        archived_members = {
            "reference_members_using_tolerance": comparison["archived_boundary_indices_using_tolerance"],
            "reference_members_excluded": comparison["archived_boundary_indices_excluded"],
        }

    before = baseline["result"]["score"]
    after = candidate["result"]["score"]
    reference = json.loads((ROOT / f"problem{number}" / "reference.json").read_text())
    feasible = candidate["candidate_feasible"] if number == 3 else candidate["feasible"]
    if not feasible or not after > max(before, reference["score"]):
        raise ValueError(f"Problem {number} did not produce a feasible improvement")
    if number < 3 and not baseline["feasible"]:
        raise ValueError(f"Problem {number} reference is infeasible")
    violation = candidate["result"]["feasibility"]
    if number == 3:
        violation = violation[-1]
    return {
        "problem": number, "archived_score": reference["score"],
        "baseline_score": before, "candidate_score": after, "score_delta": after - before,
        "added_design_feasible": feasible, "baseline": baseline, "candidate": candidate,
        "published_source": ARCHIVE_URL + reference["result_filename"],
        "evaluator_version": version("constellaration"),
        "relative_gain_over_published": after / reference["score"] - 1,
        "added_design_normalized_violation": violation,
        "added_design_uses_tolerance": violation > 0,
        **archived_members,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, choices=(1, 2, 3), default=1,
                        help="maximum concurrent benchmarks (default: 1)")
    with ThreadPoolExecutor(max_workers=parser.parse_args().jobs) as pool:
        print(json.dumps(list(pool.map(compare, (1, 2, 3))), indent=2))
