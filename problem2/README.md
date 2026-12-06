# Simple-to-build QI baseline

Use the Python 3.11 environment and pinned requirements described in [the installation instructions](../problem1/README.md). From the repository root run `.venv/bin/python problem2/replay.py`.

The bundled result contains the complete July 1 boundary submitted by scadena-pf. The program checks the record checksum, calls the official high-fidelity evaluator, then requests the raw measurements for its five constraints. Table 4 reports the ALM-NGOpt objective to two decimal places and the aggregate violation to three. The replay requires official feasibility and agreement at both published precisions. It is deterministic and uses no random seed. [Published comparison](https://papers.neurips.cc/paper_files/paper/2025/file/16ad312fea1c72be0fc72be04e8c8555-Paper-Datasets_and_Benchmarks_Track.pdf#page=9)

## Improved design

Run `.venv/bin/python problem2/improve.py` to score the archived baseline and the generated shape under identical settings. The design subtracts 0.00005 from the radial cosine coefficient at m=1, n=0. The program outputs the exact generated Fourier boundary, the five measured constraints for each shape, and their signed differences. The signed trial log includes the unsuccessful positive step.
