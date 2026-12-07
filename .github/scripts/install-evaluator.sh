#!/usr/bin/env bash
set -euo pipefail

sudo apt-get update
sudo apt-get install --no-install-recommends -y build-essential gfortran libnetcdf-dev pkg-config
python -m pip install pybind11==2.13.6
export NETCDF_DIR="$(nc-config --prefix)"
export CMAKE_PREFIX_PATH="$NETCDF_DIR:$(python -m pybind11 --cmakedir)"
python -m pip install -r problem1/requirements.txt
python -m pip check
