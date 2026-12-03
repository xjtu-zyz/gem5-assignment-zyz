#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 ]]; then
    echo "usage: $0 /path/to/a/COPY/of/gem5" >&2
    exit 2
fi

destination="$1"
overlay_dir="$(cd "$(dirname "$0")" && pwd)"

if [[ ! -f "$destination/SConstruct" ]]; then
    echo "destination is not a gem5 source tree: $destination" >&2
    exit 2
fi

mkdir -p "$destination/src/dev/matrix_accelerator"
cp -f "$overlay_dir/src/dev/matrix_accelerator/"* \
    "$destination/src/dev/matrix_accelerator/"

dev_sconscript="$destination/src/dev/SConscript"
if ! grep -q "matrix_accelerator/SConscript" "$dev_sconscript"; then
    printf '\nSConscript("matrix_accelerator/SConscript")\n' \
        >> "$dev_sconscript"
fi

echo "Overlay installed in: $destination"
echo "Rebuild with:"
echo "  cd $destination"
echo "  scons build/RISCV/gem5.opt -j\"\$(nproc)\""

