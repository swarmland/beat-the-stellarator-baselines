"""Evaluate all three published references and their candidate designs."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def run(*args):
    output = subprocess.check_output([sys.executable, *args], cwd=ROOT, text=True)
    return json.loads(output)


def compare(number):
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
        baseline = run("problem3/front.py", "baseline")
        candidate = run("problem3/front.py", "extended")

    before = baseline["result"]["score"]
    after = candidate["result"]["score"]
    reference = json.loads((ROOT / f"problem{number}" / "reference.json").read_text())
    feasible = candidate["candidate_feasible"] if number == 3 else candidate["feasible"]
    if not feasible or not after > max(before, reference["score"]):
        raise ValueError(f"Problem {number} did not produce a feasible improvement")
    if number < 3 and not baseline["feasible"]:
        raise ValueError(f"Problem {number} reference is infeasible")
    return {
        "problem": number, "archived_score": reference["score"],
        "baseline_score": before, "candidate_score": after, "score_delta": after - before,
        "added_design_feasible": feasible, "baseline": baseline, "candidate": candidate,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, choices=(1, 2, 3), default=1,
                        help="maximum concurrent benchmarks (default: 1)")
    with ThreadPoolExecutor(max_workers=parser.parse_args().jobs) as pool:
        print(json.dumps(list(pool.map(compare, (1, 2, 3))), indent=2))
