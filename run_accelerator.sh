#!/usr/bin/env bash
set -euo pipefail

gem5_bin="${GEM5:-${GEM5_ROOT:-/root/cssys/gem5}/build/RISCV/gem5.opt}"
here="$(cd "$(dirname "$0")" && pwd)"
project="$here"
matrix_size="${MATRIX_SIZE:-64}"

mkdir -p "$project/results/accelerator"

"$gem5_bin" \
    --outdir="$project/results/accelerator/accelerator" \
    -re "$here/run_accelerator.py" \
    --mode accelerator \
    --cpu timing \
    --matrix-size "$matrix_size"

"$gem5_bin" \
    --outdir="$project/results/accelerator/o3-cpu" \
    -re "$here/run_accelerator.py" \
    --mode cpu \
    --cpu o3 \
    --matrix-size "$matrix_size"

echo "Results: $project/results/accelerator"

