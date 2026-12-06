# Replay the geometric baseline

From the repository root, create a Python 3.11 environment and run the following commands. The pins in requirements.txt were resolved for CPython 3.11.18 on Apple Silicon. Building booz-xform from source requires the NetCDF C headers and library. If they are installed outside the default search path, set NETCDF_DIR and CMAKE_PREFIX_PATH to their installation prefix.

```sh
python3.11 -m venv .venv
.venv/bin/python -m pip install -r problem1/requirements.txt
.venv/bin/python problem1/replay.py
```

The bundled reference.json is the geometric result that scadena-pf submitted on July 2, 2025. The script checks the complete record against a SHA-256 digest before reading the boundary. Its maximum elongation and normalized constraint violation round to the ALM-NGOpt values in Table 4. The replay evaluates the saved output of that optimizer and uses no random seed. [Archived boundary and full-precision reference](https://huggingface.co/datasets/proxima-fusion/constellaration-bench-results/blob/987d91f5785e62e6dc9f26561d5b3878dd3c0dcd/geometrical/2025-07-02T06-59-39.077726_geometrical_results.json) · [Benchmark paper, Table 4](https://papers.neurips.cc/paper_files/paper/2025/file/16ad312fea1c72be0fc72be04e8c8555-Paper-Datasets_and_Benchmarks_Track.pdf#page=9)

The official evaluator minimizes maximum elongation. The three constraints cover aspect ratio, average triangularity and the magnitude of edge rotational transform per field period. The evaluator decides feasibility using its published tolerance. The replay reports the raw constraint values, the differences from the archived result, and the time spent scoring and independently extracting the constraints. [Official evaluator v0.2.6](https://github.com/proximafusion/constellaration/blob/v0.2.6/src/constellaration/problems.py)
