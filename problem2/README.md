# Simple-to-build QI baseline

Use the Python 3.11 environment and pinned requirements described in [the installation instructions](../problem1/README.md). From the repository root run `.venv/bin/python problem2/replay.py`.

The bundled result contains the complete July 1 boundary submitted by scadena-pf. The program checks the record checksum, calls the official high-fidelity evaluator, then requests the raw measurements for its five constraints. Table 4 reports the ALM-NGOpt objective to two decimal places and the aggregate violation to three. The replay requires official feasibility and agreement at both published precisions. It is deterministic and uses no random seed. [Published comparison](https://papers.neurips.cc/paper_files/paper/2025/file/16ad312fea1c72be0fc72be04e8c8555-Paper-Datasets_and_Benchmarks_Track.pdf#page=9)

## Improved design

Run `.venv/bin/python problem2/improve.py` to score the archived baseline and the generated shape under identical settings. The design subtracts 0.00005 from the radial cosine coefficient at m=1, n=0. The program outputs the exact generated Fourier boundary, the five measured constraints for each shape, and their signed differences. The signed trial log includes the unsuccessful positive step.

The replay reports the exact scored boundary and checks signed differences against the full-precision archive. It budgets 0.00001 for the objective, 0.000001 for score and 0.000001 for normalized violation. These comparison budgets exceed the measured solver drift while remaining below the paper’s reporting precision. The published design’s normalized violation was 0.00903442. On the fresh replay, log₁₀ QI was −3.96386239 and the edge mirror ratio was 0.20030532. Both exceed their nominal limits and are accepted under the official 0.01 tolerance. [Full fresh replay](evidence/archived-parity.json)
