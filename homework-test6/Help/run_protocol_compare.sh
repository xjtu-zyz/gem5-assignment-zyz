#!/usr/bin/env bash
set -euo pipefail

# Compare two Ruby protocols using the same legacy workload configuration.
# Build one executable per protocol before running this script.

here="$(cd "$(dirname "$0")" && pwd)"
project="$here/gem5-assignment-zyz"
gem5_source="${GEM5_SOURCE:-/root/cssys/gem5}"
gem5_mesi="${GEM5_MESI:-$gem5_source/build/RISCV/gem5.opt}"
gem5_moesi="${GEM5_MOESI:-/root/cssys/gem5-moesi/build/RISCV/gem5.opt}"
binary="${BINARY:-$project/workloads/matmul/mm-ijk-gem5}"

if [[ ! -x "$gem5_mesi" ]]; then
    echo "MESI executable not found: $gem5_mesi" >&2
    exit 1
fi
if [[ ! -x "$gem5_moesi" ]]; then
    echo "MOESI executable not found: $gem5_moesi" >&2
    exit 1
fi
if [[ ! -f "$gem5_source/configs/deprecated/example/se.py" ]]; then
    echo "gem5 se.py not found under: $gem5_source" >&2
    exit 1
fi

common=(
    --ruby
    --cpu-type=RiscvO3CPU
    --num-cpus=2
    --l1i_size=64KiB
    --l1i_assoc=8
    --l1d_size=64KiB
    --l1d_assoc=8
    --l2_size=256KiB
    --l2_assoc=4
    --mem-type=DDR4_2400_8x8
    --mem-size=2GiB
    -c "$binary"
    --options=64
)

mkdir -p "$project/results/protocol/mesi"
mkdir -p "$project/results/protocol/moesi"

"$gem5_mesi" \
    --outdir="$project/results/protocol/mesi" \
    "$gem5_source/configs/deprecated/example/se.py" \
    "${common[@]}"

"$gem5_moesi" \
    --outdir="$project/results/protocol/moesi" \
    "$gem5_source/configs/deprecated/example/se.py" \
    "${common[@]}"

echo "Protocol comparison results: $project/results/protocol"

