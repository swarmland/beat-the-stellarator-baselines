"""Score strict candidates and compare to the published and replayed references."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from importlib.metadata import version
import json

from compare import ROOT, run


def compare_strict(number):
    archive = json.loads((ROOT / f"problem{number}/reference.json").read_text())
    if number == 1:
        baseline = run("problem1/replay.py")
        candidate = run("problem1/strict.py", "--scale", "2")
    elif number == 2:
        baseline = run("problem2/replay.py")
        candidate = run("problem2/strict.py")
    else:
        baseline = run("problem3/front.py", "baseline")
        candidate = run("problem3/gaps.py", "score")

    result = candidate["candidate"]["result"] if number == 2 else candidate["result"]
    violations = result["feasibility"] if number == 3 else [result["feasibility"]]
    if not violations or any(v != 0 for v in violations):
        raise ValueError(f"Problem {number} candidate has a nonzero normalized violation")
    score = result["score"]
    if not score > max(archive["score"], baseline["result"]["score"]):
        raise ValueError(f"Problem {number} candidate failed to beat both reference scores")
    return dict(problem=number, published_score=archive["score"], baseline=baseline,
                candidate=candidate, candidate_score=score, relative_gain=score/archive["score"]-1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, choices=(1, 2, 3), default=1)
    with ThreadPoolExecutor(max_workers=parser.parse_args().jobs) as pool:
        print(json.dumps(dict(constellaration=version("constellaration"),
                              comparisons=list(pool.map(compare_strict, (1, 2, 3)))), indent=2))
