# Replay the geometric baseline

From the repository root, create a Python 3.11 environment and run the following commands. The pins in requirements.txt were resolved for CPython 3.11.18 on Apple Silicon. Building booz-xform from source requires the NetCDF C headers and library. If they are installed outside the default search path, set NETCDF_DIR and CMAKE_PREFIX_PATH to their installation prefix.

```sh
python3.11 -m venv .venv
.venv/bin/python -m pip install -r problem1/requirements.txt
.venv/bin/python problem1/replay.py
```

### Clean installation on Apple Silicon

On CPython 3.11.18 and macOS 26.5.2, the booz-xform 0.0.9 source build required the CMake configuration directory from the pinned pybind11 package. For a new environment, set `NETCDF_DIR` to the prefix containing your NetCDF C headers and library. Then run the following from the repository root.

```sh
python3.11 -m venv .venv
export PATH="$PWD/.venv/bin:$PATH"
python -m pip --isolated install --index-url https://pypi.org/simple --no-cache-dir pybind11==2.13.6
export CMAKE_PREFIX_PATH="$NETCDF_DIR:$(python -m pybind11 --cmakedir)"
python -m pip --isolated install --index-url https://pypi.org/simple --no-cache-dir -r problem1/requirements.txt
python -m pip check
python -c 'from importlib.metadata import version; from constellaration import problems; print(version("constellaration"), problems.__file__)'
```

The verified build used NetCDF C 4.9.3. Pip built a native arm64 wheel for booz-xform and reported no broken requirements. The last command should print `0.2.6` and a `problems.py` path under the new virtual environment.

The bundled reference.json is the geometric result that scadena-pf submitted on July 2, 2025. The script checks the complete record against a SHA-256 digest before reading the boundary. Its maximum elongation and normalized constraint violation round to the ALM-NGOpt values in Table 4. The replay evaluates the saved output of that optimizer and uses no random seed. [Archived boundary and full-precision reference](https://huggingface.co/datasets/proxima-fusion/constellaration-bench-results/blob/987d91f5785e62e6dc9f26561d5b3878dd3c0dcd/geometrical/2025-07-02T06-59-39.077726_geometrical_results.json) · [Benchmark paper, Table 4](https://papers.neurips.cc/paper_files/paper/2025/file/16ad312fea1c72be0fc72be04e8c8555-Paper-Datasets_and_Benchmarks_Track.pdf#page=9)

The official evaluator minimizes maximum elongation. The three constraints cover aspect ratio, average triangularity and the magnitude of edge rotational transform per field period. The evaluator decides feasibility using its published tolerance. The replay reports the raw constraint values, the differences from the archived result, and the time spent scoring and independently extracting the constraints. [Official evaluator v0.2.6](https://github.com/proximafusion/constellaration/blob/v0.2.6/src/constellaration/problems.py)

The baseline replay checks both the rounded paper values and the full-precision archive. The absolute comparison tolerances are 0.000001 each for objective and normalized violation, and 0.00005/9 for score. The objective and violation budgets allow solver drift above the measured errors of 6.45 × 10⁻¹² and 1.91 × 10⁻¹¹ while staying below the paper’s reporting precision. These comparison tolerances apply to replay agreement. The official evaluator supplies the physics feasibility decision.

## Generate the improved boundary

From the same environment, run `.venv/bin/python problem1/improve.py`. The deterministic step adds 0.0002 to the radial cosine coefficient with poloidal index 1 and toroidal index 0 (array column 4). The script scores the original and generated boundaries, prints the full candidate and all three measured constraint values, and exits unsuccessfully if the candidate fails to beat either baseline score. The search used the first successful step from the ordered trial sizes +0.0002, −0.0002, +0.0001 and −0.0001. It uses no random numbers.

## Candidate with positive nominal margins

Run `.venv/bin/python problem1/strict.py` to reconstruct and score the six-coefficient radial correction to the first improved design. The search estimated the gradients of maximum elongation and the three raw constraints using one-sided steps of 0.00003 and the high-fidelity forward model. A linear program minimized the predicted elongation within a box of radius 0.0003. The target limits were 3.99975 for aspect ratio, −0.50015 for triangularity, and 0.3001 for absolute edge transform per period. The replay applies the resulting rounded steps and reports measurements from the official evaluator and forward model.

## Signed single-coefficient search

Run `python problem1/signed_search.py` to evaluate the archived boundary and all four signed changes of the radial cosine coefficient with poloidal index 1 and toroidal index 0. The first improving accepted step is +0.0002. The official score is 0.9694854267146759, a small gain of about 0.00289% over the published 0.9694573991433482. Its normalized violation is 0.0001928430, and its triangularity and edge transform miss their nominal limits. This comparison uses the official tolerance, as does the archived reference. The geometric scale-2 correction in the strict comparison has a higher score and zero violation. [Four trials, raw constraints and reconstructed first improvement](evidence/signed-search.json)

For a standalone clean comparison, run `python problem1/strict.py --scale 2 --compare-baseline`. The script requires zero official normalized violation and positive raw slack in all three constraints. It checks that the design beats both the published reference and its fresh replay. The scale-2 design scores 0.9696509349523795, 0.01996% above the published result, and clears the three limits by 0.00258715 in aspect ratio, 0.00032790 in average triangularity and 0.00025234 in absolute transform per period. [Full comparison and exact boundary](evidence/strict-baseline-comparison.json)

## Compare fixed radial step lengths

Run `python problem1/scale_sweep.py` to replay scales 1, 2, 4 and 8 with the official evaluator. A candidate must have zero normalized violation and positive slack in all three nominal constraints. Scale 2 gains 0.0000822514 over scale 1. Scale 4 also passes and beats the published benchmark, with a lower score than scale 1. Scale 8 scores below the published benchmark. The report keeps the unsuccessful alternatives and their exact coefficients. [Clean scale sweep](evidence/scale-sweep-confirmation.json)

## Radial repair in the deterministic optimizer

The `nominal-margin-repair` trial applies five radial Fourier edits to the scale-1 optimizer boundary. The published ConStellaration 0.2.6 `GeometricalProblem.evaluate` replay took 96.18 seconds and returned **0.9698097839229751** with exactly zero normalized violation. The relative score increase over the previous optimized candidate is **0.01166%**. The tightest normalized slack increased from **0.0003016604374459497** to **0.0005244746371553255**, a factor of **1.74**. Aspect ratio is 3.9935546673414217, average triangularity is −0.5002622373185777 and absolute edge transform per field period is 0.30018122635250927. [Input hashes, exact boundary, edits and signed constraints](evidence/optimizer-radial-margin-replay.json)

Mixed radial and vertical trial combinations exceeded the nominal triangularity limit. The largest radial extrapolations also missed that limit. The selected radial-only trial clears all three nominal limits. [Published Geometric baseline](https://huggingface.co/datasets/proxima-fusion/constellaration-bench-results/resolve/987d91f5785e62e6dc9f26561d5b3878dd3c0dcd/geometrical/2025-07-02T06-59-39.077726_geometrical_results.json)

Run `python optimize_strict.py --jobs 3 --output optimized-dataset` and `python verify_dataset.py --jobs 3 --dataset optimized-dataset` from the repository root in the pinned environment. The optimizer audit records the selected variant and Fourier edits. The Geometric `evaluate` helper in `problem1/replay.py` reports the raw constraints for a supplied boundary.
