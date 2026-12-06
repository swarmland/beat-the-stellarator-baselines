# Independent benchmark verification

The gains are small, on the order of one part in 10,000. Relative to the published scores they are **+0.01148% geometric, +0.02920% simple-to-build QI and +0.00621% MHD-stable hypervolume**. The simple-to-build candidate exceeds three nominal limits (aspect ratio, QI residual and mirror ratio). It passes only under the official 0.01 normalized-violation tolerance, with violation 0.00744404.

**The published simple-to-build baseline also relies on that tolerance.** Its archived violation is 0.00903442. On replay its log₁₀ QI residual was −3.96386239 (limit ≤ −4) and its edge mirror ratio was 0.20030532 (limit ≤ 0.2). Its aspect ratio was 9.99999605, inside the nominal limit of 10. [Baseline measurements](evidence/verification.json)

| Benchmark | Published baseline | Fresh baseline | Fresh candidate | Gain over published |
|---|---:|---:|---:|---:|
| Geometric | [0.9694573991433482](https://huggingface.co/datasets/proxima-fusion/constellaration-bench-results/resolve/987d91f5785e62e6dc9f26561d5b3878dd3c0dcd/geometrical/2025-07-02T06-59-39.077726_geometrical_results.json) | 0.9694573991440648 | 0.9695686835490163 | +0.000111284405668 |
| Simple-to-build QI | [0.4307230550411947](https://huggingface.co/datasets/proxima-fusion/constellaration-bench-results/resolve/987d91f5785e62e6dc9f26561d5b3878dd3c0dcd/simple_to_build/2025-07-01T19-59-48.038381_simple_to_build_results.json) | 0.4307230272261422 | 0.4308488370482347 | +0.00012578200704 |
| MHD-stable QI | [129.796069251409](https://huggingface.co/datasets/proxima-fusion/constellaration-bench-results/resolve/987d91f5785e62e6dc9f26561d5b3878dd3c0dcd/mhd_stable/2025-07-02T07-38-21.817193_mhd_stable_results.json) | 129.7960646568415 | 129.80412321072197 | +0.00805395931297 |

All three reference files matched their linked upstream records byte for byte at dataset revision `987d91f5785e62e6dc9f26561d5b3878dd3c0dcd`.

## Evaluator and environment

The run used a fresh clone of commit `6d227e58af8db2329f097e1a0909f38d77db1e71` and a new CPython 3.11.18 virtual environment on arm64 macOS 26.5.2. Dependencies came from PyPI with the committed pins. Pip reported no broken requirements and system site packages were disabled. The native build used NetCDF C 4.9.3. The replay uses fixed Fourier coefficients and no random draws.

The installed package was `constellaration==0.2.6`. All 50 installed package payload files matched the published wheel byte for byte, including `problems.py` and the forward model. The wheel SHA-256 was `1bf58ade757b6fefa8bf3bf8bc2b74d9aa94e0d454f4ddcc49db0bd9d848c9a9`. The scoring calls were `GeometricalProblem.evaluate`, `SimpleToBuildQIStellarator.evaluate` and `MHDStableQIStellarator.evaluate`. [PyPI release](https://pypi.org/project/constellaration/0.2.6/) · [Official scoring functions](https://github.com/proximafusion/constellaration/blob/v0.2.6/src/constellaration/problems.py)

## Feasibility

The package accepts a boundary when every normalized constraint violation is at most 0.01. Raw limits below are nominal. The reported violation and acceptance decision come from the package.

| Benchmark | Candidate measurement | Nominal limit | Fresh value |
|---|---|---:|---:|
| Geometric | Aspect ratio | ≤ 4 | 3.99784093328 |
| Geometric | Average triangularity | ≤ −0.5 | -0.500145261904 |
| Geometric | Absolute edge transform per period | ≥ 0.3 | 0.300098655168 |
| Simple-to-build QI | Aspect ratio | ≤ 10 | 10.0030690917 |
| Simple-to-build QI | Absolute edge transform per period | ≥ 0.25 | 0.253660904488 |
| Simple-to-build QI | log₁₀ QI residual | ≤ −4 | -3.97022382759 |
| Simple-to-build QI | Edge mirror ratio | ≤ 0.2 | 0.200718902792 |
| Simple-to-build QI | Maximum elongation | ≤ 5 | 4.59306194019 |
| MHD-stable QI | Absolute edge transform per period | ≥ 0.25 | 0.25468339329 |
| MHD-stable QI | log₁₀ QI residual | ≤ −3.5 | -3.57169622847 |
| MHD-stable QI | Edge mirror ratio | ≤ 0.25 | 0.244615846805 |
| MHD-stable QI | Flux compression in bad curvature | ≤ 0.9 | 0.881409222016 |
| MHD-stable QI | Vacuum well | ≥ 0 | 0.000240629631988 |

Geometric normalized violation was 0.0. Simple-to-build QI had violation 0.00744404310298. Its aspect ratio, QI residual and mirror ratio exceeded their nominal limits and passed the official tolerance.

The original MHD-stable set contained four boundaries. Their normalized violations in archive order were 0.103582256931, 0, 0.0012682016407, 0.00209452517301. The first exceeded 0.01 and was excluded by the official hypervolume function. The added fifth boundary had violation 0.0.

## Reproduction

Set `NETCDF_DIR` to the NetCDF C installation prefix. The first clean pip install failed to locate the pybind11 CMake configuration while building booz-xform. The commands below expose that configuration explicitly. Run these commands with CPython 3.11.18.

```sh
git clone --branch all-benchmark-comparisons https://github.com/swarmland/beat-the-stellarator-baselines.git repo
git -C repo checkout --detach 6d227e58af8db2329f097e1a0909f38d77db1e71
python3.11 -m venv env
export PATH="$PWD/env/bin:$PATH"
python -m pip --isolated install --index-url https://pypi.org/simple --no-cache-dir pybind11==2.13.6
export CMAKE_PREFIX_PATH="$NETCDF_DIR:$(python -m pybind11 --cmakedir)"
python -m pip --isolated install --index-url https://pypi.org/simple --no-cache-dir -r repo/problem1/requirements.txt
env/bin/python -m pip check
cd repo
../env/bin/python compare.py --jobs 3 > ../run.json
```

SciPy emitted a cross-section `fsolve` progress warning during the MHD-stable evaluation. The evaluator returned all points and the comparison exited successfully.

The baseline and candidate result objects for every benchmark exactly matched the preceding branch transcript. The fresh output includes both generated single-design boundaries, the added MHD-stable boundary, every objective and normalized violation, and timings. [Fresh run JSON](evidence/verification.json)

## Positive-well MHD follow-up

Three additions with zero normalized violation yield hypervolume 130.265705603652 (+0.36183% against the archive). Two retained archival points rely on tolerance. [Replay, trials and feasibility checks](problem3/README.md#mhd-additions-with-positive-vacuum-well)

## Repaired MHD midpoint

Adding the repaired midpoint yields 131.414718370383 hypervolume (+1.24707% against the archive). All four additions have zero normalized violation. Two inherited points use tolerance. [Full score, midpoint constraints and reproducibility](problem3/README.md#repaired-midpoint-with-positive-vacuum-well)

## Entirely strict MHD front

All seven official normalized violations are zero. The set hypervolume is 130.782643092437 (+0.76010% over the published archive). [Raw constraints for every member and official replay](problem3/README.md#entirely-strict-seven-boundary-mhd-front)

## Nine-boundary strict MHD front

The official score is 131.387295326439 (+1.22594% against the archive). All nine normalized violations are zero. [Trial limits and clean full-set replay](problem3/README.md#filling-gaps-in-the-strict-mhd-front)
