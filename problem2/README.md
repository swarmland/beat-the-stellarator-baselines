# Simple-to-build QI baseline

Use the Python 3.11 environment and pinned requirements described in [the installation instructions](../problem1/README.md). From the repository root run `.venv/bin/python problem2/replay.py`.

The bundled result contains the complete July 1 boundary submitted by scadena-pf. The program checks the record checksum, calls the official high-fidelity evaluator, then requests the raw measurements for its five constraints. Table 4 reports the ALM-NGOpt objective to two decimal places and the aggregate violation to three. The replay requires official feasibility and agreement at both published precisions. It is deterministic and uses no random seed. [Published comparison](https://papers.neurips.cc/paper_files/paper/2025/file/16ad312fea1c72be0fc72be04e8c8555-Paper-Datasets_and_Benchmarks_Track.pdf#page=9)

## Improved design

Run `.venv/bin/python problem2/improve.py` to score the archived baseline and the generated shape under identical settings. The design subtracts 0.00005 from the radial cosine coefficient at m=1, n=0. The program outputs the exact generated Fourier boundary, the five measured constraints for each shape, and their signed differences. The signed trial log includes the unsuccessful positive step.

## Strictly feasible follow-up

The new boundary scores **0.432195528374** against the authors’ **0.430723055041** (+0.34186%). Its official normalized violation is **0.0**. The published baseline exceeded the nominal QI and mirror limits. Its archived violation was 0.00903442. The earlier candidate also exceeded the aspect-ratio limit and had violation 0.00744404. Both earlier designs passed under the official 0.01 tolerance. [Published baseline](https://huggingface.co/datasets/proxima-fusion/constellaration-bench-results/blob/987d91f5785e62e6dc9f26561d5b3878dd3c0dcd/simple_to_build/2025-07-01T19-59-48.038381_simple_to_build_results.json)

| Quantity | Nominal requirement | Fresh measurement |
|---|---:|---:|
| Aspect ratio | ≤ 10 | 9.9988198340 |
| Absolute edge transform per field period | ≥ 0.25 | 0.2535931125 |
| log₁₀ QI | ≤ −4 | -4.0001606014 |
| Edge mirror ratio | ≤ 0.2 | 0.1999684518 |
| Maximum elongation | ≤ 5 | 4.6251315970 |

The QI and mirror margins remain narrow. These values establish feasibility at benchmark fidelity. They do not quantify robustness to changes in the boundary or physical realization.

Run `python problem2/strict.py` from the repository root in the pinned environment. A clean remote clone at `eafb94797148a311a185dc14cb85419f26836e94` ran this command in a new CPython 3.11.18 environment. All 50 evaluator package files matched the published ConStellaration 0.2.6 wheel. The script reconstructs the selected boundary from eight changes to the authors’ Fourier coefficients, calls the official scoring function and separately reruns the high-fidelity forward model for all five raw constraints.

Finite-difference sensitivities and bounded linear optimization generated candidate changes. Smaller adjustments around promising trials brought QI and mirror ratio inside their limits simultaneously. The search log records 59 evaluated trial boundaries, including failures and seven with zero violation. Trial 110 was selected for the clean replay. Every change is relative to the archived boundary and uses zero-based array indices. No random draws are required. [Search results](evidence/strict-search.json) · [Official replay and boundary](evidence/strict.json) · [Video](evidence/strict.mp4)
