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
