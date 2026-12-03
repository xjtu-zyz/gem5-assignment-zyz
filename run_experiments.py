"""Automation entry point for all Experiment-six simulation batches."""

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT
RESULTS = PROJECT / "results"


def find_gem5(explicit=None):
    candidates = [
        explicit,
        os.environ.get("GEM5"),
        PROJECT.parent.parent / "gem5" / "build" / "RISCV" / "gem5.opt",
        Path("/root/gem5/build/RISCV/gem5.opt"),
        Path("/root/cssys/gem5/build/RISCV/gem5.opt"),
    ]
    for candidate in candidates:
        if candidate and Path(candidate).exists():
            return Path(candidate)
    raise FileNotFoundError(
        "gem5.opt not found; pass --gem5 or set the GEM5 environment variable"
    )


def run(gem5, outdir, config, *arguments):
    if outdir.exists():
        shutil.rmtree(outdir)
    outdir.mkdir(parents=True)
    command = [
        str(gem5),
        f"--outdir={outdir}",
        "-re",
        str(ROOT / config),
        *map(str, arguments),
    ]
    print("[run]", " ".join(command), flush=True)
    result = subprocess.run(command, cwd=PROJECT, check=False)
    if result.returncode == 0:
        return

    simerr = outdir / "simerr.txt"
    if simerr.exists():
        lines = simerr.read_text(
            encoding="utf-8", errors="replace"
        ).splitlines()
        print("\n--- simerr.txt (last 30 lines) ---", file=sys.stderr)
        for line in lines[-30:]:
            print(line, file=sys.stderr)

    raise RuntimeError(
        f"gem5 failed with exit code {result.returncode}: {outdir}"
    )


def run_single_core(gem5, three_level_gem5=None):
    configurations = [(2, gem5)]
    if three_level_gem5:
        configurations.append((3, three_level_gem5))
    for cache_level, executable in configurations:
        for core in ("big", "little"):
            for workload in ("matmul", "bfs", "bubble"):
                run(
                    executable,
                    RESULTS / "single" / f"mesi{cache_level}-{core}-{workload}",
                    "run_single_core.py",
                    "--core",
                    core,
                    "--workload",
                    workload,
                    "--cache-level",
                    cache_level,
                )


def run_scheduler(gem5, three_level_gem5=None):
    pairs = (
        ("matmul", "bfs"),
        ("matmul", "bubble"),
        ("bfs", "bubble"),
    )
    configurations = [(2, gem5)]
    if three_level_gem5:
        configurations.append((3, three_level_gem5))
    for cache_level, executable in configurations:
        for first, second in pairs:
            for mapping in ("policy", "swapped"):
                run(
                    executable,
                    RESULTS
                    / "scheduler"
                    / f"mesi{cache_level}-{first}-{second}-{mapping}",
                    "run_hetero_scheduler.py",
                    "--task0",
                    first,
                    "--task1",
                    second,
                    "--mapping",
                    mapping,
                    "--cache-level",
                    cache_level,
                )


def run_cache_study(gem5):
    matrix = PROJECT / "workloads" / "matmul" / "mm-ijk-gem5"
    for replacement in ("LRU", "LFU"):
        for prefetch in ("none", "stride"):
            run(
                gem5,
                RESULTS
                / "cache"
                / f"matrix-{replacement.lower()}-{prefetch}",
                "run_cache_study.py",
                "--binary",
                matrix,
                "--arguments",
                "64",
                "--replacement",
                replacement,
                "--prefetch",
                prefetch,
            )


def run_accelerator(gem5, _three_level_gem5=None):
    for mode, cpu in (("accelerator", "timing"), ("cpu", "o3")):
        run(
            gem5,
            RESULTS / "accelerator" / f"{mode}-{cpu}",
            "run_accelerator.py",
            "--mode",
            mode,
            "--cpu",
            cpu,
            "--matrix-size",
            "64",
        )


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--gem5",
        help="Path to a RISC-V gem5.opt",
    )
    parser.add_argument(
        "--gem5-three-level",
        help="Optional gem5.opt built with PROTOCOL=MESI_Three_Level",
    )
    parser.add_argument(
        "--gem5-accelerator",
        help="Optional gem5.opt containing MatrixMultiplyAccelerator",
    )
    parser.add_argument(
        "--suite",
        choices=("all", "single", "scheduler", "cache", "accelerator"),
        default="single",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    gem5 = find_gem5(args.gem5)

    if args.suite == "all":
        run_single_core(gem5, args.gem5_three_level)
        run_scheduler(gem5, args.gem5_three_level)
        run_cache_study(gem5)
        run_accelerator(args.gem5_accelerator or gem5)
    else:
        if args.suite == "single":
            run_single_core(gem5, args.gem5_three_level)
        elif args.suite == "scheduler":
            run_scheduler(gem5, args.gem5_three_level)
        elif args.suite == "cache":
            run_cache_study(gem5)
        else:
            run_accelerator(args.gem5_accelerator or gem5)

    collect_script = ROOT / "collect_stats.py"
    if not collect_script.exists():
        collect_script = ROOT / "homework-test6" / "collect_stats.py"

    subprocess.run(
        [sys.executable, str(collect_script)],
        cwd=PROJECT,
        check=True,
    )


if __name__ == "__main__":
    main()

