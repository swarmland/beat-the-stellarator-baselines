# Independent verification of the strict benchmark designs

The original comparison reported small gains (+0.01148% geometric, +0.02920% Simple-to-build and +0.00621% MHD hypervolume). Its Simple-to-build design exceeded the nominal aspect-ratio, QI and mirror limits and passed only under the official 0.01 tolerance. The published Simple-to-build baseline also needed that tolerance: it exceeded the QI and mirror limits, with archived normalized violation 0.00903442. [Original comparison and source data](https://github.com/swarmland/beat-the-stellarator-baselines/blob/f1eb76d/VERIFY.md)

The strict follow-up uses a scale-2 geometric correction, an eight-coefficient Simple-to-build correction and an entirely strict nine-boundary MHD front. Every submitted boundary has zero official normalized violation. The fresh run evaluated the three published reference submissions and all three replacements.

| Benchmark | Published score | Fresh baseline | Fresh strict score | Relative gain over published |
|---|---:|---:|---:|---:|
| Geometric | [0.9694573991433482](https://huggingface.co/datasets/proxima-fusion/constellaration-bench-results/resolve/987d91f5785e62e6dc9f26561d5b3878dd3c0dcd/geometrical/2025-07-02T06-59-39.077726_geometrical_results.json) | 0.96945739914406 | 0.96965093495238 | **+0.01996%** |
| Simple-to-build QI | [0.4307230550411947](https://huggingface.co/datasets/proxima-fusion/constellaration-bench-results/resolve/987d91f5785e62e6dc9f26561d5b3878dd3c0dcd/simple_to_build/2025-07-01T19-59-48.038381_simple_to_build_results.json) | 0.43072302722614 | 0.43219552837445 | **+0.34186%** |
| MHD-stable hypervolume | [129.796069251409](https://huggingface.co/datasets/proxima-fusion/constellaration-bench-results/resolve/987d91f5785e62e6dc9f26561d5b3878dd3c0dcd/mhd_stable/2025-07-02T07-38-21.817193_mhd_stable_results.json) | 129.79606465684 | 131.38729532644 | **+1.22594%** |

## Feasibility

| Candidate | Measurement | Nominal limit | High-fidelity replay |
|---|---|---:|---:|
| Geometric | Aspect ratio | ≤ 4 | 3.9974128526 |
| Geometric | Average triangularity | ≤ −0.5 | -0.5003278967 |
| Geometric | Absolute edge transform per period | ≥ 0.3 | 0.3002523351 |
| Simple-to-build | Aspect ratio | ≤ 10 | 9.9988198340 |
| Simple-to-build | Absolute edge transform per period | ≥ 0.25 | 0.2535931125 |
| Simple-to-build | log₁₀ QI | ≤ −4 | -4.0001606014 |
| Simple-to-build | Mirror ratio | ≤ 0.2 | 0.1999684518 |
| Simple-to-build | Maximum elongation | ≤ 5 | 4.6251315970 |

The Simple-to-build candidate clears the QI limit by 0.00016060 and the mirror-ratio limit by 0.00003155. These are narrow numerical margins. The MHD replay returned nine objective pairs and nine zero violations. Every vacuum well is positive. Three additional trial mixtures failed the official tolerance and were excluded. The published MHD reference includes one boundary above tolerance and two that need tolerance. [Seven original strict members and raw limits](problem3/README.md#entirely-strict-seven-boundary-mhd-front) · [Two added members and rejected trials](problem3/README.md#filling-gaps-in-the-strict-mhd-front)

## Reproduction

The input checkout was a fresh remote clone of `ed4c3d2ebcd1c8f334ddf3630c14ee721d374fdd`. The install used a new CPython 3.11.18 virtual environment with system site packages disabled, the branch’s pinned dependencies and a cached local native wheel for booz-xform 0.0.9. All 166 installed dependency versions exactly matched the committed pins, and the dependency checker found them compatible. All 50 installed ConStellaration package files matched the published 0.2.6 wheel. Its SHA-256 is `1bf58ade757b6fefa8bf3bf8bc2b74d9aa94e0d454f4ddcc49db0bd9d848c9a9`. Scoring uses the package's GeometricalProblem.evaluate, SimpleToBuildQIStellarator.evaluate and MHDStableQIStellarator.evaluate. The experiment uses fixed Fourier coefficients with no random draws. [PyPI release](https://pypi.org/project/constellaration/0.2.6/) · [Official scoring functions](https://github.com/proximafusion/constellaration/blob/v0.2.6/src/constellaration/problems.py)

Create the pinned environment using the [verified installation commands](problem1/README.md#clean-installation-on-apple-silicon). Then run the following from the repository root, with that environment’s Python active.

```sh
python compare_strict.py --jobs 3 > strict-comparison.json
```

The runner checks each candidate against the published score and fresh reference score. It requires exactly zero normalized violation for each submitted member. The official baseline and candidate results, scalar constraints, all nine MHD objective pairs and a video summary are linked below. The seven parent MHD boundaries are stored separately from the two new boundaries in the transcript. [Fresh run](evidence/strict-comparison.json) · [MHD parent boundaries](problem3/evidence/all-strict-front.json) · [Video](evidence/strict-comparison.mp4)

SciPy emitted a cross-section root-finder progress warning during evaluation. The runner completed all three comparisons.

## Replaying the original comparisons

Run `python compare.py --jobs 3` to reproduce the original smaller gains. The machine-readable report now includes the pinned source URL, evaluator version, relative gain and added boundary’s normalized violation for each benchmark. The original Simple-to-build candidate exceeds three nominal limits. Its violation is 0.00744404, and the published reference also relies on tolerance, with archived violation 0.00903442. On MHD, the addition has zero violation, two inherited members rely on tolerance and one is excluded. The clean rerun completed despite a SciPy cross-section progress warning. [Original-design clean replay](evidence/historical-comparison-replay.json)

## Portable lower-gap MHD extension

The twelve-boundary strict dataset scores 132.067310547600, up 1.74985% over the published MHD score. All twelve official violations are zero. [Full replay](problem3/evidence/lower-gap-front.json) · [Portable dataset](dataset/README.md)

## Twenty-two-member MHD continuation

The three published evaluator calls reproduce from the portable dataset with zero violation on each of 24 boundaries. MHD hypervolume is 132.135805685088 (+1.80263% over the published baseline and about +0.06849514 versus the twelve-member set). [Official dataset replay](evidence/continuation-dataset-replay.json)

## Thirty-five-boundary optimizer replay

Six Fourier repairs at interpolation fractions 0.3000, 0.3512, 0.3768, 0.4152, 0.4600 and 0.5500 extend the optimizer through the middle of the lower MHD Pareto gap. The published ConStellaration 0.2.6 `MHDStableQIStellarator.evaluate` replay took 1831.67 seconds and returned hypervolume **133.5230392591844**, with zero normalized violation on all 35 distinct boundaries. The gain is **+0.7047191896754** (+0.53059%) over the 29-boundary optimizer score of 132.818320069509 and **+2.87140%** over the published baseline of 129.796069251409. [Published MHD baseline](https://huggingface.co/datasets/proxima-fusion/constellaration-bench-results/resolve/987d91f5785e62e6dc9f26561d5b3878dd3c0dcd/mhd_stable/2025-07-02T07-38-21.817193_mhd_stable_results.json)

Each addition has a positive vacuum well. The tightest margins among the six are 0.00098585 for absolute edge transform, 0.00446039 for log10 QI, 0.00116924 for mirror ratio, 0.00114606 for flux compression, and 0.00010662 for vacuum well. Separate exploratory trials at fractions 0.65–0.76 exceeded the nominal flux-compression limit and were excluded. [Raw constraints and complete evaluator output](problem3/evidence/middle-gap-optimizer-replay.json) · [Exact Fourier edits](problem3/optimizer-recipes.json)

In the pinned evaluator environment, run `python optimize_strict.py --jobs 3 --output optimized-dataset` to regenerate the boundaries and the optimizer audit. In a separate invocation, run `python verify_dataset.py --jobs 3 --dataset optimized-dataset` to recompute all three benchmark scores from the exported coefficients.

## Thirty-eight-boundary optimizer replay

Three additional Fourier repairs at fractions 0.628, 0.80 and 0.85 close more of the lower MHD gap. A separate published ConStellaration 0.2.6 `MHDStableQIStellarator.evaluate` run took 2173.77 seconds and measured hypervolume **133.88609148264555**. That is **+0.3630522234612** over the 35-boundary set and **+3.15111%** over the published baseline of 129.796069251409. All 38 distinct boundaries had exactly zero normalized violation. [Published baseline](https://huggingface.co/datasets/proxima-fusion/constellaration-bench-results/resolve/987d91f5785e62e6dc9f26561d5b3878dd3c0dcd/mhd_stable/2025-07-02T07-38-21.817193_mhd_stable_results.json)

Each of the three additions has positive vacuum well. The tightest flux-compression margin occurs at fraction 0.628, with 0.8999021971780156 against the nominal limit of 0.9. Several intervening 0.65–0.76 repairs exceeded the nominal compression limit and were excluded. The optimizer and independent verification commands in the preceding section regenerate and replay these additional boundaries. [All raw constraints, objective pairs and input checksums](problem3/evidence/upper-gap-optimizer-replay.json) · [Exact Fourier edits](problem3/optimizer-recipes.json)

## Fifty-boundary optimizer replay

Twelve deterministic Fourier mixtures fill four higher-gradient intervals. Each uses the quarter, midpoint, or three-quarter interpolation between one of the input parent pairs `(5, 7)`, `(6, 8)`, `(7, 6)`, and `(8, 2)`. Recipes identify both parents by zero-based position in the hash-verified MHD input dataset. The optimizer checks their field periods, symmetry, and array dimensions before blending.

A complete published ConStellaration 0.2.6 `MHDStableQIStellarator.evaluate` replay took 3062.87 seconds. All 50 distinct boundaries reported exactly zero normalized violation. Hypervolume was **134.3193693019182**, a gain of **0.4332778192726** over the 38-boundary set and **+3.48493%** over published 129.796069251409. The minimum vacuum well among the twelve new boundaries is 0.00002753570733343076. [Published baseline](https://huggingface.co/datasets/proxima-fusion/constellaration-bench-results/resolve/987d91f5785e62e6dc9f26561d5b3878dd3c0dcd/mhd_stable/2025-07-02T07-38-21.817193_mhd_stable_results.json)

The optimizer and verifier commands above regenerate from the pinned dataset and independently replay the generated boundaries. [All objective pairs, raw constraints, and parent hashes](problem3/evidence/high-gradient-optimizer-replay.json) · [Exact interpolation recipes](problem3/optimizer-recipes.json)

## Fifty-five-boundary optimizer replay

Five deterministic repairs use input parent 2, the highest-gradient boundary in the earlier front. The new endpoint reaches gradient scale length **11.258446779720359**, up from 11.058210448627769, with aspect ratio 12.028961770357837. All five additions clear every nominal limit and have positive vacuum wells. The smallest vacuum well among them is 0.00003300617913437921. A preliminary single-coefficient probe returned a negative well, and a stronger direct extrapolation exceeded the nominal QI limit. Both trials were excluded.

A complete published ConStellaration 0.2.6 `MHDStableQIStellarator.evaluate` run took 3375.24 seconds. It returned hypervolume **135.9212876071596** and exactly zero normalized violation on all 55 distinct boundaries. The first 50 Fourier arrays match the separately evaluated 50-boundary set. The gain is **1.6019183052414** over that set and **+4.71911%** over the published baseline of 129.796069251409. [Published baseline](https://huggingface.co/datasets/proxima-fusion/constellaration-bench-results/resolve/987d91f5785e62e6dc9f26561d5b3878dd3c0dcd/mhd_stable/2025-07-02T07-38-21.817193_mhd_stable_results.json)

The optimizer and independent verifier commands above regenerate and replay the same recipes. [Parent checksum, raw feasibility, rejected trials and complete objectives](problem3/evidence/gradient-endpoint-optimizer-replay.json) · [Exact Fourier edits](problem3/optimizer-recipes.json)

## Fifty-six-boundary optimizer replay

One secant repair extends gradient scale length to **11.33247272999827** at aspect ratio 12.054770261996149. It returned zero normalized violation under all five nominal limits. Its positive vacuum well is **0.00006389689867383061**, and log10 QI is **−3.5157777485663497**. A slightly higher-gradient screen at 11.338025378012395 yielded a narrower well of 0.00002540538218818122 and log10 QI of −3.5072361471245426. A stronger direct extrapolation exceeded nominal QI and was excluded. [Raw constraints, parent hash and comparison screens](problem3/evidence/wider-endpoint-optimizer-replay.json)

The complete published ConStellaration 0.2.6 `MHDStableQIStellarator.evaluate` replay took 3761.35 seconds. It returned **56 exact zero violations** and hypervolume **136.50944078869165**, up **0.5881531815321** over the independently verified 55-boundary set and **+5.17225%** over published 129.796069251409. The optimizer and verifier commands above rebuild the exact repair from the pinned input. [Exact Fourier edits](problem3/optimizer-recipes.json) · [Published baseline](https://huggingface.co/datasets/proxima-fusion/constellaration-bench-results/resolve/987d91f5785e62e6dc9f26561d5b3878dd3c0dcd/mhd_stable/2025-07-02T07-38-21.817193_mhd_stable_results.json)

## Fifty-seven-boundary optimizer replay

One buffered secant repair extends the gradient scale length to **11.413958500046704** at aspect ratio 12.088246297970883. Its measured log10 QI is **−3.5188321520548156** against the nominal −3.5 limit, and its positive vacuum well is **0.00007006570005188872**. The two larger unbuffered steps exceeded nominal QI and were excluded. [Parent checksum, all raw constraints, and excluded trials](problem3/evidence/buffered-endpoint-optimizer-replay.json)

The full published ConStellaration 0.2.6 `MHDStableQIStellarator.evaluate` replay took 4342.80 seconds and returned **57 exact zero violations**. Hypervolume is **137.15413613153504**, up **0.6446953428434** over the independently verified 56-boundary set and **+5.66894%** over the published baseline of 129.796069251409. The optimizer and verifier commands above regenerate and replay the exact boundaries. [Ordered Fourier edits](problem3/optimizer-recipes.json) · [Published baseline](https://huggingface.co/datasets/proxima-fusion/constellaration-bench-results/resolve/987d91f5785e62e6dc9f26561d5b3878dd3c0dcd/mhd_stable/2025-07-02T07-38-21.817193_mhd_stable_results.json)

## Fifty-eight-boundary optimizer replay

A refined endpoint repair increases gradient scale length to **11.512211218496702** at aspect ratio 12.133118808546067. Its log10 QI is **−3.5129683311869626** against the nominal −3.5 limit. Its vacuum well is **0.00009230594970134825**, and flux compression is **0.8927724547503225** against the nominal 0.9 limit. Two larger exploratory repairs exceeded nominal QI and were excluded. Their normalized violations were 0.0016358679353181773 and 0.005867305119321843. [All five raw constraints, parent checksum and excluded trials](problem3/evidence/refined-endpoint-optimizer-replay.json)

The complete published ConStellaration **0.2.6** `MHDStableQIStellarator.evaluate` replay took 4305.68 seconds and returned **58 exact zero violations**. Hypervolume is **137.92707859431854**, up **0.7729424627835** from the independently verified 57-boundary set and **+6.26445%** over the published baseline of 129.796069251409. The first 57 Fourier arrays match the preceding replay exactly. The optimizer and verifier commands above regenerate and replay the exact boundaries. [Exact Fourier edits](problem3/optimizer-recipes.json) · [Published baseline](https://huggingface.co/datasets/proxima-fusion/constellaration-bench-results/resolve/987d91f5785e62e6dc9f26561d5b3878dd3c0dcd/mhd_stable/2025-07-02T07-38-21.817193_mhd_stable_results.json)
