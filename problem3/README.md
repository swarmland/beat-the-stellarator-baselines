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
