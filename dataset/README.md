# Strict ConStellaration boundary dataset

The three JSON files contain one geometric boundary, one Simple-to-build QI boundary and twenty-two MHD-stable boundaries. Each file is an ordered array of Fourier surface objects accepted by the official `SurfaceRZFourier` model. The twenty-two MHD boundaries form one set and must be evaluated together for hypervolume.

The [manifest](manifest.json) records each file’s SHA-256 digest, the official evaluator version, the published result source and score, and the measured objective and score of the supplied design. Its derivation paths point to repository records containing the exact deterministic recipes, raw feasibility checks and solver outputs. The first seven MHD objects come from the entirely strict set, followed by two checked midpoints and three lower-gap additions. Ten continuation points extend that set.

Set up the pinned environment using the [installation guide](../problem1/README.md#clean-installation-on-apple-silicon), then run this from a fresh checkout.

```sh
python verify_dataset.py --jobs 3
```

The verifier checks every file digest before starting the solvers. It loads the stored coefficients directly and calls the three published ConStellaration evaluators. The output contains scores, objective values, exact official normalized violations and scoring times. The command fails if any normalized violation is nonzero, any score fails to beat its published reference, or a score or objective differs from the recorded result by more than 0.00001 in absolute terms. The numerical replay threshold compares results across runs. The nominal constraints use zero normalized violation.

Run `python -m unittest discover -s tests` to exercise integrity and score gates without running equilibrium solvers.

The official twelve-boundary MHD set replay reproduced all twelve objective pairs and zero normalized violations. SciPy emitted a cross-section progress warning and the evaluator returned the full set. [Official MHD set replay](../problem3/evidence/lower-gap-front.json)

The prior clean-checkout replay reproduced all three scores with fourteen zero normalized violations. [Prior dataset replay](../evidence/dataset-replay-lower-gap.json)

The clean replay of the expanded dataset returned all three verified scores and 24 zero normalized violations. The 22-boundary MHD front scores 132.135805685088, +1.80263% over the published score. SciPy emitted a cross-section progress warning and the official evaluator returned the complete result. [Expanded dataset replay](../evidence/continuation-dataset-replay.json)

The [GitHub Actions workflow](../.github/workflows/verify-benchmarks.yml) runs the integrity tests and official scorer on Ubuntu 24.04 with CPython 3.11.18. It runs on dataset or verifier changes and can also be started manually from the repository’s Actions tab. A successful run publishes `verified-scores.json` as the `constellaration-verification` artifact.

## Generate a stricter scoring improvement

Run `python optimize_strict.py --jobs 3 --output optimized-dataset` from the repository root. The optimizer generates local scalar proposals from the stored strict boundaries and well-repaired MHD mixtures from the two lower-gap endpoints. The published evaluator supplies the scores and violations. The command writes a separate portable dataset only when all three results beat the stored incumbents with zero normalized violation. The output’s `optimizer-audit.json` records the tested edits, the measured candidates, and the selected options.

Verify the generated designs with `python verify_dataset.py --jobs 3 --dataset optimized-dataset`. The [optimizer CI workflow](../.github/workflows/optimize-benchmarks.yml) runs both commands in the pinned Linux environment and publishes the generated data, audit, and independent scores together.
