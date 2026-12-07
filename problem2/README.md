# Simple-to-build QI baseline

Use the Python 3.11 environment and pinned requirements described in [the installation instructions](../problem1/README.md). From the repository root run `.venv/bin/python problem2/replay.py`.

The bundled result contains the complete July 1 boundary submitted by scadena-pf. The program checks the record checksum, calls the official high-fidelity evaluator, then requests the raw measurements for its five constraints. Table 4 reports the ALM-NGOpt objective to two decimal places and the aggregate violation to three. The replay requires official feasibility and agreement at both published precisions. It is deterministic and uses no random seed. [Published comparison](https://papers.neurips.cc/paper_files/paper/2025/file/16ad312fea1c72be0fc72be04e8c8555-Paper-Datasets_and_Benchmarks_Track.pdf#page=9)

## Improved design

Run `.venv/bin/python problem2/improve.py` to score the archived baseline and the generated shape under identical settings. The design subtracts 0.00005 from the radial cosine coefficient at m=1, n=0. The program outputs the exact generated Fourier boundary, the five measured constraints for each shape, and their signed differences. The signed trial log includes the unsuccessful positive step.

The replay reports the exact scored boundary and checks signed differences against the full-precision archive. It budgets 0.00001 for the objective, 0.000001 for score and 0.000001 for normalized violation. These comparison budgets exceed the measured solver drift while remaining below the paper’s reporting precision. The published design’s normalized violation was 0.00903442. On the fresh replay, log₁₀ QI was −3.96386239 and the edge mirror ratio was 0.20030532. Both exceed their nominal limits and are accepted under the official 0.01 tolerance. [Full fresh replay](evidence/archived-parity.json)

Run `python problem2/improve.py --both-signs` to include the positive trial in the official replay. The negative step gains just 0.02920% and exceeds the nominal aspect-ratio, QI and mirror limits. It passes under the official 0.01 tolerance. The published baseline also depends on tolerance for QI and mirror. The positive step scores zero with normalized violation 0.01065339. The follow-up strict design scores 0.4321955284 with zero normalized violation. [Both signed trials, all constraints and exact boundaries](evidence/signed-search.json) · [Strict comparison](../VERIFY.md)

## Strict Simple-to-build comparison

Run `python problem2/strict.py --compare-prior` to score the published boundary, the original signed perturbation and the strict design in the same environment. The scores are 0.430723027226, 0.430848837048 and 0.432195528374. The first two use the official tolerance. The strict design has zero normalized violation and clears the QI and mirror limits by 0.0001606014 and 0.0000315482. Its candidate generator uses trial 110 from the recorded coefficient search. The trial log keeps rejected and accepted steps. [Clean three-design replay](evidence/strict-comparison.json) · [Search measurements](evidence/strict-search.json) · [Replay video](evidence/strict.mp4)

## A larger minimum margin in the deterministic optimizer

The optimizer includes a `nominal-margin-repair` trial that applies three radial Fourier edits after the scale-1 candidate. A separate replay in a fresh environment using published ConStellaration 0.2.6 returned **0.43224452584114614** with exactly zero normalized violation. The score gain over the previous optimized candidate is **+0.00152%**. The tightest normalized slack increases from **2.44473 × 10⁻⁵** to **6.00049 × 10⁻⁵**, or **2.45×**. Aspect ratio is the tightest constraint for both candidates, and it improves from 9.999755526850496 to 9.999399951364694 against a limit of 10. The QI and mirror slacks are narrower than before and both remain positive. [Exact edits, reconstructed boundary, raw and signed constraints](evidence/optimizer-nominal-margin-replay.json)

The published reference scored 0.4307230550411947 and needed the official 0.01 tolerance. Its archived violation was 0.00903442, with QI and mirror above nominal limits. Six preliminary larger repair candidates also exceeded the nominal QI limit and were excluded. [Published reference](https://huggingface.co/datasets/proxima-fusion/constellaration-bench-results/resolve/987d91f5785e62e6dc9f26561d5b3878dd3c0dcd/simple_to_build/2025-07-01T19-59-48.038381_simple_to_build_results.json)

Run `python optimize_strict.py --jobs 3 --output optimized-dataset` from the repository root in the pinned environment. The optimizer audit identifies the selected trial and exact edits. Run `python verify_dataset.py --jobs 3 --dataset optimized-dataset` to independently score the generated coefficients. The Simple-to-build `evaluate` helper in `problem2/replay.py` also reports all five raw constraints for a supplied boundary.
