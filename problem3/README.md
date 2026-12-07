# MHD-stable Pareto front

Use the Python 3.11 environment from [the installation instructions](../problem1/README.md). Run both commands from the repository root.

```sh
.venv/bin/python problem3/front.py baseline
.venv/bin/python problem3/front.py extended
```

The first command scores all four boundaries in the archived July 2 scadena-pf submission. The second appends a fifth boundary by adding 0.00005 to the m=1, n=0 radial cosine coefficient of the second archived boundary. Both call the official MHDStableQIStellarator.evaluate method with the complete set. The original submission includes an infeasible point. The official evaluator filters infeasible points when computing the hypervolume. Its two objectives are to increase the magnetic gradient scale length and decrease the aspect ratio.

The programs use the same fixed inputs and need no random seed. They report every reference objective and violation relative to the published record. The extended run also reports the generated boundary and all five candidate constraint measurements. The 0.0001 hypervolume tolerance is over twenty times the 0.0000046 difference observed between the archived value and the initial local rerun. Compare the reported set scores to measure improvement.

SciPy may emit an fsolve progress warning while estimating the cross-section of an archived boundary. The evaluator returned all four reference pairs in the initial replay. [Official scored archive](https://huggingface.co/datasets/proxima-fusion/constellaration-bench-results/blob/987d91f5785e62e6dc9f26561d5b3878dd3c0dcd/mhd_stable/2025-07-02T07-38-21.817193_mhd_stable_results.json)

## Interpolating between distinct archived boundaries

The original five-point improvement is small (0.00621% over the archive). This experiment tests whether points between different parent designs fill a larger part of the objective-space gap. The interpolated additions can rely on the official 0.01 feasibility tolerance. Inspect their raw vacuum-well values in the trial evidence.

Run `.venv/bin/python problem3/interpolate.py trial --index N` for each N from 0 through 5 to reproduce the six high-fidelity screening records. Mixtures use zero-based parent indices and the same fraction for radial cosine and vertical sine coefficients. The search uses no random seed. The full-set command below takes the original four boundaries and appends every officially feasible trial from the committed screening results. It checks the normalized violation of every added point and requires at least a 1% gain over the author archive.

```sh
.venv/bin/python problem3/interpolate.py score
```

The Pareto screen retains feasible interpolations that are nondominated by the feasible archived points or other eligible trials. In a fresh replay it selected the 0.25, 0.50 and 0.75 mixtures of parents 1 and 3. The official hypervolume is 131.915011445378, up 1.63252% over the published score. Each selected mixture has a slightly negative vacuum well and uses the official tolerance. The three rejected trials remain in the report. SciPy emitted a cross-section progress warning and returned every objective pair. [Clean score and screening decisions](evidence/anchor-selection-confirmation.json)

## MHD additions with positive vacuum well

Adding three boundaries with zero normalized violation raises official hypervolume from **129.796069251409** to **130.265705603652** (+0.36183%). Two inherited points still use tolerance and one inherited point fails the official feasibility test. For comparison, the three tolerance-dependent additions on the other branch reached 131.915011445378 (+1.63252%). The two experiments use the same four original boundaries. [Published reference](https://huggingface.co/datasets/proxima-fusion/constellaration-bench-results/blob/987d91f5785e62e6dc9f26561d5b3878dd3c0dcd/mhd_stable/2025-07-02T07-38-21.817193_mhd_stable_results.json)

The search varied the mixing fraction between archived boundaries 1 and 3 (zero-based indices). It required positive vacuum well and zero normalized violation for every addition.

| Fraction | Vacuum well | Normalized violation | Included |
|---:|---:|---:|---|
| 0.025 | +0.0001936789 | 0.0000000000 | Yes |
| 0.050 | +0.0001443590 | 0.0000000000 | Yes |
| 0.100 | +0.0000468327 | 0.0000000000 | Yes |
| 0.150 | -0.0000463944 | 0.0004639438 | No |

Run `python problem3/interpolate.py trial --positive-well --index N` for indices 0 through 3 to repeat the high-fidelity screen. The last trial emitted a SciPy cross-section root-finder progress warning and exceeded the nominal well limit. The set score was evaluated from a fresh clone of commit `fc46df1cc001ac5520fc26e131d6659688c12e07` with the published ConStellaration 0.2.6 package in the audited CPython 3.11.18 environment. Reproduce it with `python problem3/interpolate.py score --positive-well`. [Full score and boundaries](evidence/well-front.json) · [Raw trial evidence](evidence/well-trials.json) · [Video](evidence/well-front.mp4)

A fresh run also prints the tolerance-assisted comparison and the excluded and tolerance-dependent inherited indices. The positive-well set scores 130.265705603652, up 0.36183% from the published archive and 1.64930584173 below the tolerance-assisted extension. Both retained inherited exceptions are archived indices 2 and 3. [Complete positive-well comparison](evidence/positive-well-confirmation.json)

## Repaired midpoint with positive vacuum well

The official MHD hypervolume is **131.414718370383**, up **1.24707%** from the published 129.796069251409 and **1.14901277** from the three-addition positive-well set (130.265705603652). All four additions have zero normalized violation. Of the four inherited boundaries, two use the official tolerance, one meets nominal feasibility and one is filtered out. The earlier three-addition set that relied on negative vacuum wells scored 131.915011445378. [Published archive](https://huggingface.co/datasets/proxima-fusion/constellaration-bench-results/blob/987d91f5785e62e6dc9f26561d5b3878dd3c0dcd/mhd_stable/2025-07-02T07-38-21.817193_mhd_stable_results.json)

At the 50% mixture between archived boundaries 1 and 3, the unmodified vacuum well was −0.0005326489. Six single-coefficient probes at ±0.0005 all retained negative wells. Their finite differences identified a joint correction that reduced two radial coefficients and raised one vertical coefficient. All three tested amplitudes then passed nominal feasibility. The largest tested amplitude (0.0008) yielded the largest well and highest screening hypervolume. The chosen array indices and changes appear in trial 2. [Coefficients](repair-design.json) · [All nine trials](evidence/repair-trials.json)

| Midpoint measurement | Nominal requirement | Independent high-fidelity replay |
|---|---:|---:|
| Absolute edge transform per period | ≥ 0.25 | 0.2516400371 |
| log₁₀ QI | ≤ −3.5 | -3.6290155457 |
| Edge mirror ratio | ≤ 0.25 | 0.2419370010 |
| Flux compression | ≤ 0.9 | 0.8769701743 |
| Vacuum well | ≥ 0 | 0.0002650759 |

A fresh remote clone at `82d28d94626b575fa2eedd647fe0bb5b48e39b55` used the audited ConStellaration 0.2.6 wheel in CPython 3.11.18. From the root, run `python problem3/repair.py trial --index 2` for the selected boundary and `python problem3/repair.py score` for the complete eight-boundary set. Trial indices 0 through 8 reproduce the screening measurements. These deterministic runs use the pinned archive and require no seed. [Official set replay](evidence/repaired-front.json) · [Raw midpoint replay](evidence/repaired-midpoint.json) · [Video](evidence/repaired-front.mp4)

SciPy emitted a cross-section root-finder progress warning during the full set evaluation. The evaluator returned all eight objective pairs and violations.

For an independent comparison of both midpoint shapes, run `python problem3/repair.py score --well-comparison`. It re-evaluates the full set, then measures the original and repaired midpoint at the same fidelity. The signed correction raises vacuum well from −0.0005326489 to +0.0002650759 and reduces nominal violation to zero. [Full replay and before-and-after constraints](evidence/midpoint-repair-confirmation.json)

## Entirely strict seven-boundary MHD front

The official evaluator gives **130.782643092437** hypervolume against **129.796069251409** published (+0.98657384, **+0.76010%**). All seven normalized violations are zero. All seven vacuum wells are positive. The published set includes two points that need the official 0.01 tolerance. [Published archive](https://huggingface.co/datasets/proxima-fusion/constellaration-bench-results/blob/987d91f5785e62e6dc9f26561d5b3878dd3c0dcd/mhd_stable/2025-07-02T07-38-21.817193_mhd_stable_results.json)

The new set drops the infeasible archived boundary 0, keeps archived boundary 1, and replaces archived boundaries 2 and 3. The same signed three-coefficient correction repairs the QI limit for boundary 2 and the vacuum well for boundary 3 at different amplitudes. The other four members are the three small mixtures of archived parents 1 and 3 and their repaired midpoint. All indices are zero based.

| Set member | Absolute edge transform ≥ 0.25 | log₁₀ QI ≤ −3.5 | Mirror ratio ≤ 0.25 | Flux compression ≤ 0.9 | Vacuum well ≥ 0 |
|---|---:|---:|---:|---:|---:|
| Archived 1 | 0.25470143 | -3.57369333 | 0.24505435 | 0.88214435 | +0.00024313 |
| Repaired 2 | 0.25557394 | -3.51165795 | 0.24897316 | 0.88115762 | +0.00098930 |
| Repaired 3 | 0.25079273 | -3.62989212 | 0.22052763 | 0.86838949 | +0.00015671 |
| Mixture 0.025 | 0.25453392 | -3.58323445 | 0.24415714 | 0.88351277 | +0.00019368 |
| Mixture 0.050 | 0.25436670 | -3.59092740 | 0.24329672 | 0.88044183 | +0.00014436 |
| Mixture 0.100 | 0.25403683 | -3.60519738 | 0.24162290 | 0.88623450 | +0.00004683 |
| Repaired midpoint | 0.25164004 | -3.62901555 | 0.24193700 | 0.87697017 | +0.00026508 |

The table uses high-fidelity trial measurements. The full set replay recomputed all objective pairs and normalized violations from the exact boundaries. A fresh remote clone at `0a3ecdf558707777440ff6a927d1c4e68622aac8` ran `python problem3/all_strict.py score` with the published ConStellaration 0.2.6 wheel in the audited CPython 3.11.18 environment. Run `python problem3/all_strict.py trial --index N` for indices 0 through 9 to reproduce the parent checks. The experiment uses fixed coefficients and no random seed. [Selection and amplitudes](all-strict-design.json) · [Parent trial log](evidence/all-strict-trials.json) · [Full set and boundaries](evidence/all-strict-front.json) · [Video](evidence/all-strict-front.mp4)

SciPy emitted a cross-section root-finder progress warning during the set evaluation. The scorer returned all seven objective pairs and violations.

The fresh set scorer matches each recomputed objective pair against its saved high-fidelity trial and emits all seven constraint records with the complete Fourier boundaries. Every individual record has positive well, and all seven official set violations are zero. [Fresh member-by-member replay](evidence/all-strict-confirmation.json)

## Filling gaps in the strict MHD front

Two new midpoints raise official hypervolume from **130.782643092437** to **131.387295326439** (+0.60465223). The new front is **+1.22594%** above the published 129.796069251409. All nine boundaries have zero normalized violation. Three candidate mixtures in the lower-aspect-ratio gap failed even the official 0.01 tolerance and were excluded. [Published archive](https://huggingface.co/datasets/proxima-fusion/constellaration-bench-results/blob/987d91f5785e62e6dc9f26561d5b3878dd3c0dcd/mhd_stable/2025-07-02T07-38-21.817193_mhd_stable_results.json)

Parent numbers below index the [seven strict boundaries](evidence/all-strict-front.json), starting from zero. The row order is the trial index. The two accepted midpoints both have positive vacuum wells. All three rejected mixtures have negative wells and exceed the QI limit. The 0.50 and 0.75 mixtures of parents 1 and 0 also exceed the compression limit.

| Parents | Fraction | Absolute edge transform ≥ 0.25 | log₁₀ QI ≤ −3.5 | Mirror ≤ 0.25 | Compression ≤ 0.9 | Well ≥ 0 | Violation |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1, 0 | 0.25 | 0.25355284 | -3.46787657 | 0.24840658 | 0.89657114 | -0.00113418 | 0.01134183 |
| 1, 0 | 0.50 | 0.25249690 | -3.37858012 | 0.24847230 | 0.91769380 | -0.00284713 | 0.03469140 |
| 1, 0 | 0.75 | 0.25288339 | -3.44343776 | 0.24669707 | 0.91728497 | -0.00283792 | 0.02837922 |
| 5, 6 | 0.50 | 0.25276709 | -3.65713361 | 0.24052849 | 0.88958284 | 0.00009045 | 0.00000000 |
| 6, 2 | 0.50 | 0.25078571 | -3.66857492 | 0.23069993 | 0.87293233 | 0.00003309 | 0.00000000 |

A fresh clone of commit `9394889` used the published ConStellaration 0.2.6 evaluator in CPython 3.11.18. Use `python problem3/gaps.py trial --index N` for indices 0–4 and `python problem3/gaps.py score` for the complete nine-boundary set. The script verifies the parent record checksum and uses fixed Fourier interpolation without random draws. [Five raw trials](evidence/strict-gap-trials.json) · [Official set score and added boundaries](evidence/strict-gap-front.json) · [Video](evidence/strict-gap-front.mp4)

SciPy emitted a cross-section root-finder progress warning. The official evaluator returned all nine objective pairs and violations.

![Objective pairs for the seven- and nine-member strict fronts and the three rejected mixtures](evidence/strict-gap-front.png)

## Compare the archived and extended fronts

Run `python problem3/front.py compare` to score both sets in the same environment. The published hypervolume is 129.796069251409 and the four-boundary replay gives 129.7960646568415. Adding one strictly feasible boundary gives 129.804123210722, a small +0.00621% gain over the published score. Of the inherited points, zero-based indices 2 and 3 rely on tolerance and index 0 is excluded. The replay logs each difference from the archive and all five raw constraints for the addition. SciPy emitted a cross-section progress warning and the evaluator returned all objective pairs. [Clean comparison report](evidence/archived-front-comparison.json)

## Score both signed radial additions

Run `python problem3/paired.py` to score the four published boundaries plus both signed 0.00005 changes to the radial cosine coefficient of archived boundary 1. The six-boundary set reaches 129.808486699888, up 0.0043634892 from the five-boundary replay and about 0.00957% from the published set. Both additions have zero normalized violation. Archived boundaries 2 and 3 still rely on tolerance, and the evaluator excludes archived boundary 0. SciPy issued a cross-section progress warning during the clean replay and returned all six objective pairs. [Fresh score and exact added boundaries](evidence/paired-confirmation.json) · [Replay video](evidence/paired.mp4)

The fresh nine-member run checks that both retained midpoint objective pairs match their screening measurements. It records the three rejected trials alongside the selected boundaries, and all nine official violations are zero. Hypervolume increases by 0.6046522340 over the seven-boundary set. [Nine-member confirmation](evidence/strict-gap-confirmation.json)


## Twelve-boundary strict front

The official evaluator scores 132.067310547600, **+1.74985%** over the published 129.796069251409. It gains 0.680015221 over the nine-member set and 0.152299102 over the tolerance-assisted extension. All twelve official violations are zero. The three new members are two short mixtures from lower endpoint 1 and a repaired 5% mixture from upper endpoint 0. The repaired addition has a narrow log₁₀ QI margin of 0.00330932.

Run `python problem3/lower_gap.py` to replay the complete set and compare against both earlier fronts. Use `--trial TRIAL_ID` to rerun one of the 17 recorded screens. The trial log includes the mirror-limited larger corrections, the higher-well candidate that crossed the QI limit, and the six finite-difference probes used to fit the accepted upper repair. SciPy emitted a cross-section progress warning in the full run, which returned every objective pair. [Trial records](evidence/lower-gap-trials.json) · [Full set and exact boundaries](evidence/lower-gap-front.json)

## Lower-gap continuation

Run `python problem3/continue_lower_gap.py` to regenerate the 22-boundary MHD dataset. It starts with the checksum-verified twelve-member set and adds ten distinct designs. Five use short mixtures from lower endpoint 1. Five scale the measured six-coefficient well correction along short mixtures from upper endpoint 0.

The screening log records all sixteen high-fidelity trials and exact edits. Twelve passed the nominal limits, four failed, and ten were selected using the measured objective pairs. Use `python problem3/continue_lower_gap.py --trial 0-0.0425` to remeasure a specific repair, or change the ID to any other recorded trial. Use `python verify_dataset.py --jobs 3` to score the entire portable dataset with the official evaluator. [Screening log and recipes](evidence/lower-gap-continuation-trials.json)
