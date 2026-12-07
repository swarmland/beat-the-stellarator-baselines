# Replay the geometric baseline

From the repository root, create a Python 3.11 environment and run the following commands. The pins in requirements.txt were resolved for CPython 3.11.18 on Apple Silicon. Building booz-xform from source requires the NetCDF C headers and library. If they are installed outside the default search path, set NETCDF_DIR and CMAKE_PREFIX_PATH to their installation prefix.

```sh
python3.11 -m venv .venv
.venv/bin/python -m pip install -r problem1/requirements.txt
.venv/bin/python problem1/replay.py
```

The bundled reference.json is the geometric result that scadena-pf submitted on July 2, 2025. The script checks the complete record against a SHA-256 digest before reading the boundary. Its maximum elongation and normalized constraint violation round to the ALM-NGOpt values in Table 4. The replay evaluates the saved output of that optimizer and uses no random seed. [Archived boundary and full-precision reference](https://huggingface.co/datasets/proxima-fusion/constellaration-bench-results/blob/987d91f5785e62e6dc9f26561d5b3878dd3c0dcd/geometrical/2025-07-02T06-59-39.077726_geometrical_results.json) · [Benchmark paper, Table 4](https://papers.neurips.cc/paper_files/paper/2025/file/16ad312fea1c72be0fc72be04e8c8555-Paper-Datasets_and_Benchmarks_Track.pdf#page=9)

The official evaluator minimizes maximum elongation. The three constraints cover aspect ratio, average triangularity and the magnitude of edge rotational transform per field period. The evaluator decides feasibility using its published tolerance. The replay reports the raw constraint values, the differences from the archived result, and the time spent scoring and independently extracting the constraints. [Official evaluator v0.2.6](https://github.com/proximafusion/constellaration/blob/v0.2.6/src/constellaration/problems.py)

## Generate the improved boundary

From the same environment, run `.venv/bin/python problem1/improve.py`. The deterministic step adds 0.0002 to the radial cosine coefficient with poloidal index 1 and toroidal index 0 (array column 4). The script scores the original and generated boundaries, prints the full candidate and all three measured constraint values, and exits unsuccessfully if the candidate fails to beat either baseline score. The search used the first successful step from the ordered trial sizes +0.0002, −0.0002, +0.0001 and −0.0001. It uses no random numbers.

## Candidate with positive nominal margins

Run `.venv/bin/python problem1/strict.py` to reconstruct and score the six-coefficient radial correction to the first improved design. The search estimated the gradients of maximum elongation and the three raw constraints using one-sided steps of 0.00003 and the high-fidelity forward model. A linear program minimized the predicted elongation within a box of radius 0.0003. The target limits were 3.99975 for aspect ratio, −0.50015 for triangularity, and 0.3001 for absolute edge transform per period. The replay applies the resulting rounded steps and reports measurements from the official evaluator and forward model.

## Signed single-coefficient search

Run `python problem1/signed_search.py` to evaluate the archived boundary and all four signed changes of the radial cosine coefficient with poloidal index 1 and toroidal index 0. The first improving accepted step is +0.0002. The official score is 0.9694854267146759, a small gain of about 0.00289% over the published 0.9694573991433482. Its normalized violation is 0.0001928430, and its triangularity and edge transform miss their nominal limits. This comparison uses the official tolerance, as does the archived reference. The geometric scale-2 correction in the strict comparison has a higher score and zero violation. [Four trials, raw constraints and reconstructed first improvement](evidence/signed-search.json)
