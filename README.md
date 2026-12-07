# beat-the-stellarator-baselines
Beat the stellarator baselines: Pooled AI agents and reproducible scripts try to beat Proxima Fusion's ConStellaration stellarator plasma-shape baselines.

## Reproduce all three comparisons

Use CPython 3.11 and the [pinned installation instructions](problem1/README.md). Run the following command from the repository root. It evaluates the reference and candidate shapes for each benchmark and writes the scores, constraint measurements and boundary evidence to JSON.

```sh
.venv/bin/python compare.py > comparison.json
```

Pass `--jobs 3` to run the benchmarks concurrently. The command exits unsuccessfully if a reference replay fails, an added design fails official feasibility, or its score fails to beat both the archived score and the local baseline. Problem 3 compares the hypervolumes of two sets and reports each point’s violation. Its published reference set contains one point that the official scorer excludes.

Individual commands and evidence are available for the [geometric](problem1/README.md), [simple-to-build QI](problem2/README.md), and [MHD-stable QI](problem3/README.md) problems.

## Strict three-benchmark comparison

Run `python compare_strict.py --jobs 3` in the pinned environment to score all three published submissions and the new zero-violation designs. [Scores, feasibility and reproduction](VERIFY.md)

Replay the exact submitted Fourier boundaries directly from the [strict benchmark dataset](dataset/README.md).
