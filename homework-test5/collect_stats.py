import argparse
import configparser
import csv
import math
import pathlib
import re
import statistics


ROOT = pathlib.Path(__file__).resolve().parent
CORES = ("little", "big", "medium0", "medium1", "medium2", "medium3")
WORKLOADS = ("daxpy", "bfs", "bubble")

STAT_PATTERNS = {
    "ticks": re.compile(r"^simTicks\s+([0-9]+)"),
    "cycles": re.compile(r"^board\.processor\.cores\.core\.numCycles\s+([0-9]+)"),
    "ipc": re.compile(r"^board\.processor\.cores\.core\.ipc\s+([0-9.]+)"),
    "cpi": re.compile(r"^board\.processor\.cores\.core\.cpi\s+([0-9.]+)"),
}


def read_stats(path):
    values = {}
    with path.open(encoding="utf-8") as stats_file:
        for line in stats_file:
            for name, pattern in STAT_PATTERNS.items():
                match = pattern.search(line)
                if match:
                    values[name] = float(match.group(1))
    missing = set(STAT_PATTERNS) - set(values)
    if missing:
        raise ValueError(f"{path} is missing stats: {sorted(missing)}")
    return values


def read_cpu_config(path):
    parser = configparser.ConfigParser()
    parser.read(path, encoding="utf-8")
    section = parser["board.processor.cores.core"]
    return {
        "width": int(section["fetchWidth"]),
        "rob_size": int(section["numROBEntries"]),
        "num_int_regs": int(section["numPhysIntRegs"]),
        "num_fp_regs": int(section["numPhysFloatRegs"]),
    }


def area_score(config):
    width = config["width"]
    rob_size = config["rob_size"]
    regs = config["num_int_regs"] + config["num_fp_regs"]
    return (
        2 * width * width * rob_size
        + width * width * regs
        + 4 * width
        + 2 * rob_size
        + regs
    )


def load_results():
    results = {}
    cpu_configs = {}

    for core in CORES:
        sample_dir = ROOT / "m5out" / f"{core}-{WORKLOADS[0]}"
        config_path = sample_dir / "config.ini"
        if not config_path.is_file():
            continue
        cpu_configs[core] = read_cpu_config(config_path)

        for workload in WORKLOADS:
            run_dir = ROOT / "m5out" / f"{core}-{workload}"
            stats_path = run_dir / "stats.txt"
            if not stats_path.is_file():
                continue
            result = read_stats(stats_path)
            result["area_score"] = area_score(cpu_configs[core])
            result.update(cpu_configs[core])
            results[(core, workload)] = result

    if not results:
        raise FileNotFoundError("No complete m5out/<core>-<workload> batches found")
    return results, cpu_configs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=pathlib.Path,
        default=ROOT / "results",
    )
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)

    results, cpu_configs = load_results()

    speedups = {}
    for core in CORES:
        for workload in WORKLOADS:
            baseline = results.get(("little", workload))
            current = results.get((core, workload))
            if baseline and current:
                speedups[(core, workload)] = (
                    baseline["ticks"] / current["ticks"]
                )

    rows = []
    for (core, workload), result in sorted(results.items()):
        rows.append(
            {
                "core": core,
                "workload": workload,
                "width": result["width"],
                "rob_size": result["rob_size"],
                "num_int_regs": result["num_int_regs"],
                "num_fp_regs": result["num_fp_regs"],
                "area_score": int(result["area_score"]),
                "ticks": int(result["ticks"]),
                "cycles": int(result["cycles"]),
                "ipc": f"{result['ipc']:.6f}",
                "cpi": f"{result['cpi']:.6f}",
                "speedup_vs_little": (
                    f"{speedups[(core, workload)]:.6f}"
                    if (core, workload) in speedups
                    else ""
                ),
            }
        )

    csv_path = args.output / "summary.csv"
    with csv_path.open("w", newline="", encoding="utf-8-sig") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    summary_lines = [
        "# Experiment 5 results",
        "",
        "| Core | Workload | Width | ROB | Int regs | FP regs | Area | IPC | CPI | Speedup vs little |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in rows:
        summary_lines.append(
            "| {core} | {workload} | {width} | {rob_size} | "
            "{num_int_regs} | {num_fp_regs} | {area_score} | "
            "{ipc} | {cpi} | {speedup_vs_little} |".format(**row)
        )

    summary_lines.extend(["", "## Average results", ""])
    summary_lines.append(
        "| Core | Area | Arithmetic mean speedup | Geometric mean speedup | "
        "Arithmetic mean IPC improvement |"
    )
    summary_lines.append("|---|---:|---:|---:|---:|")
    for core in CORES:
        if core not in cpu_configs:
            continue
        core_speedups = [
            speedups[(core, workload)]
            for workload in WORKLOADS
            if (core, workload) in speedups
        ]
        ipc_improvements = [
            (
                results[(core, workload)]["ipc"]
                - results[("little", workload)]["ipc"]
            )
            / results[("little", workload)]["ipc"]
            for workload in WORKLOADS
            if (core, workload) in speedups
        ]
        if not core_speedups:
            continue
        summary_lines.append(
            f"| {core} | {area_score(cpu_configs[core])} | "
            f"{statistics.fmean(core_speedups):.6f} | "
            f"{math.prod(core_speedups) ** (1 / len(core_speedups)):.6f} | "
            f"{100 * statistics.fmean(ipc_improvements):.2f}% |"
        )

    summary_path = args.output / "summary.md"
    summary_path.write_text("\n".join(summary_lines) + "\n", encoding="utf-8")
    print(f"Wrote {csv_path}")
    print(f"Wrote {summary_path}")


if __name__ == "__main__":
    main()
