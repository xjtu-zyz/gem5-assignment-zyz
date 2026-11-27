# 自动批量运行实验五的所有核心/工作负载组合 
import argparse
import os
import pathlib
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed


ROOT = pathlib.Path(__file__).resolve().parent
GEM5 = "/root/cssys/gem5/build/RISCV/gem5.opt"
ALL_CORES = ("little", "big", "medium0", "medium1", "medium2", "medium3")
ALL_WORKLOADS = ("daxpy", "bfs", "bubble")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Run all experiment-five core/workload combinations."
    )
    parser.add_argument(
        "--cores",
        nargs="+",
        choices=ALL_CORES,
        default=list(ALL_CORES),
    )
    parser.add_argument(
        "--workloads",
        nargs="+",
        choices=ALL_WORKLOADS,
        default=list(ALL_WORKLOADS),
    )
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--overwrite", action="store_true")
    return parser.parse_args()


def prepare_output_dir(path, overwrite):
    if path.exists():
        if not overwrite:
            raise FileExistsError(
                f"{path} already exists; pass --overwrite to replace it"
            )
        shutil.rmtree(path)
    path.mkdir(parents=True)


def run_one(core, workload, overwrite):
    out_dir = ROOT / "m5out" / f"{core}-{workload}"
    prepare_output_dir(out_dir, overwrite)

    command = [
        str(GEM5),
        f"--outdir={out_dir}",
        "-re",
        str(ROOT / "run.py"),
        "--core",
        core,
        "--workload",
        workload,
    ]
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"

    print(f"[run] {core} x {workload}", flush=True)
    result = subprocess.run(
        command,
        cwd=ROOT,
        env=env,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"Simulation failed: {core} x {workload} "
            f"(exit code {result.returncode})"
        )
    print(f"[done] {core} x {workload}", flush=True)
    return core, workload


def main():
    args = parse_args()
    if not pathlib.Path(GEM5).exists():
        raise FileNotFoundError(f"gem5 executable not found: {GEM5}")
    if sys.platform == "win32":
        raise RuntimeError(
            "build/RISCV/gem5.opt is a Linux ELF executable. "
            "Run this script in WSL, a Linux container, or the Linux server."
        )
    if args.jobs < 1:
        raise ValueError("--jobs must be at least 1")

    jobs = [
        (core, workload)
        for core in args.cores
        for workload in args.workloads
    ]

    if args.jobs == 1:
        for core, workload in jobs:
            run_one(core, workload, args.overwrite)
        return

    with ThreadPoolExecutor(max_workers=args.jobs) as executor:
        futures = [
            executor.submit(run_one, core, workload, args.overwrite)
            for core, workload in jobs
        ]
        for future in as_completed(futures):
            future.result()


if __name__ == "__main__":
    sys.exit(main())
