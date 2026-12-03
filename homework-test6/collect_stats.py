# """Collect the statistics used by the Experiment-six report."""

# import argparse
# import csv
# import re
# from pathlib import Path


# ROOT = Path(__file__).resolve().parent
# PROJECT = ROOT.parent
# RESULTS = PROJECT / "results"


# METRICS = {
#     "simTicks": "simTicks",
#     "simSeconds": "simSeconds",
#     "ipc": r"board\.processor\.cores\.core\.ipc",
#     "cpi": r"board\.processor\.cores\.core\.cpi",
#     "numCycles": r"board\.processor\.cores\.core\.numCycles",
#     "l1d_miss_rate": (
#         r"board\.cache_hierarchy\.ruby_system\.l1_controllers0\."
#         r"L1Dcache.*\.(?:m_missRate|missRate)"
#     ),
#     "l2_miss_rate": (
#         r"board\.cache_hierarchy\.ruby_system\.l2_controllers0\."
#         r"L2cache.*\.(?:m_missRate|missRate)"
#     ),
#     "dram_read_bytes": r"board\.memory\.mem_ctrl\.dram\.bytes_read",
#     "dram_write_bytes": r"board\.memory\.mem_ctrl\.dram\.bytes_written",
#     "accel_commands": r"system\.accelerator\.matrix_accelerator\.commands",
#     "accel_completed": r"system\.accelerator\.matrix_accelerator\.completed",
#     "accel_dma_read_bytes": (
#         r"system\.accelerator\.matrix_accelerator\.dmaReadBytes"
#     ),
#     "accel_dma_write_bytes": (
#         r"system\.accelerator\.matrix_accelerator\.dmaWriteBytes"
#     ),
# }


# def parse_stats(path):
#     text = path.read_text(encoding="utf-8", errors="replace")
#     values = {}
#     lines = text.splitlines()
#     for key, pattern in METRICS.items():
#         matcher = re.compile(rf"^(?:{pattern})\s+([-+0-9.eE]+)")
#         for line in lines:
#             match = matcher.match(line)
#             if match:
#                 values[key] = match.group(1)
#                 break
#         else:
#             values[key] = ""
#     return values


# def main():
#     parser = argparse.ArgumentParser()
#     parser.add_argument(
#         "--results",
#         type=Path,
#         default=RESULTS,
#     )
#     parser.add_argument(
#         "--output",
#         type=Path,
#         default=RESULTS / "summary.csv",
#     )
#     args = parser.parse_args()

#     rows = []
#     for stats_file in sorted(args.results.rglob("stats.txt")):
#         row = {
#             "experiment": stats_file.parent.relative_to(args.results).as_posix()
#         }
#         row.update(parse_stats(stats_file))
#         rows.append(row)

#     args.output.parent.mkdir(parents=True, exist_ok=True)
#     fieldnames = ["experiment", *METRICS]
#     with args.output.open("w", newline="", encoding="utf-8") as output:
#         writer = csv.DictWriter(output, fieldnames=fieldnames)
#         writer.writeheader()
#         writer.writerows(rows)
#     print(f"Wrote {args.output} ({len(rows)} experiments)")


# if __name__ == "__main__":
#     main()

"""Collect the statistics used by the Experiment-six report."""

import argparse
import csv
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parent
RESULTS = PROJECT / "results"


METRICS = {
    "simTicks": "simTicks",
    "simSeconds": "simSeconds",
    "ipc": r"board\.processor\.cores\.core\.ipc",
    "cpi": r"board\.processor\.cores\.core\.cpi",
    "numCycles": r"board\.processor\.cores\.core\.numCycles",
    "l1d_miss_rate": (
        r"board\.cache_hierarchy\.ruby_system\.l1_controllers0\."
        r"L1Dcache.*\.(?:m_missRate|missRate)"
    ),
    "l2_miss_rate": (
        r"board\.cache_hierarchy\.ruby_system\.l2_controllers0\."
        r"L2cache.*\.(?:m_missRate|missRate)"
    ),
    "dram_read_bytes": r"board\.memory\.mem_ctrl\.dram\.bytes_read",
    "dram_write_bytes": r"board\.memory\.mem_ctrl\.dram\.bytes_written",
    "accel_commands": r"system\.accelerator\.matrix_accelerator\.commands",
    "accel_completed": r"system\.accelerator\.matrix_accelerator\.completed",
    "accel_dma_read_bytes": (
        r"system\.accelerator\.matrix_accelerator\.dmaReadBytes"
    ),
    "accel_dma_write_bytes": (
        r"system\.accelerator\.matrix_accelerator\.dmaWriteBytes"
    ),
}


def parse_stats(path):
    text = path.read_text(encoding="utf-8", errors="replace")
    values = {}
    lines = text.splitlines()
    for key, pattern in METRICS.items():
        matcher = re.compile(rf"^(?:{pattern})\s+([-+0-9.eE]+)")
        for line in lines:
            match = matcher.match(line)
            if match:
                values[key] = match.group(1)
                break
        else:
            values[key] = ""
    return values


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--results",
        type=Path,
        default=RESULTS,
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=RESULTS / "summary.csv",
    )
    args = parser.parse_args()

    rows = []
    for stats_file in sorted(args.results.rglob("stats.txt")):
        row = {
            "experiment": stats_file.parent.relative_to(args.results).as_posix()
        }
        row.update(parse_stats(stats_file))
        rows.append(row)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["experiment", *METRICS]
    with args.output.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {args.output} ({len(rows)} experiments)")


if __name__ == "__main__":
    main()

