"""Create the comparison figures needed by the Experiment-six report."""

import argparse
import csv
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parent


def read_rows(path):
    with path.open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))


def number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def parse_experiment(name):
    return Path(name).parts


# def setup_matplotlib():
#     try:
#         import matplotlib.pyplot as plt
#     except ImportError as exc:
#         raise SystemExit(
#             "matplotlib is required: python3 -m pip install matplotlib"
#         ) from exc
#     return plt
def setup_matplotlib():
    try:
        import matplotlib
        import matplotlib.pyplot as plt
        from matplotlib import font_manager
    except ImportError as exc:
        raise SystemExit(
            "matplotlib is required: python3 -m pip install matplotlib"
        ) from exc

    installed = {f.name for f in font_manager.fontManager.ttflist}

    # 英文：Times New Roman；Linux 无此字体时退到度量兼容的 Liberation Serif
    latin = next(
        (n for n in ("Times New Roman", "Liberation Serif", "Nimbus Roman")
         if n in installed),
        "DejaVu Serif",
    )
    # 中文：宋体。matplotlib 的注册名是 SimSun，不是“宋体”
    cjk = next(
        (n for n in ("SimSun", "Songti SC", "Noto Serif CJK SC",
                     "Source Han Serif SC", "SimHei")
         if n in installed),
        None,
    )

    matplotlib.rcParams.update({
        # 列表 = 字符级回退：先 Times New Roman，缺字再用宋体
        "font.family": [latin] + ([cjk] if cjk else []),
        "mathtext.fontset": "stix",   # 数学符号与 Times 风格一致
        "axes.unicode_minus": True,   # Times 有 U+2212，负号可正常显示
        "pdf.fonttype": 42,           # 嵌入字体，投稿/转 PDF 不掉字
        "ps.fonttype": 42,
        "savefig.dpi": 300,
    })
    return plt


def plot_single_core(rows, output, plt):
    selected = []
    for row in rows:
        parts = parse_experiment(row["experiment"])
        if len(parts) >= 2 and parts[0] == "single":
            match = re.fullmatch(r"mesi2-(big|little)-(.+)", parts[1])
            core, workload = match.groups() if match else (None, None)
            if not core:
                match = re.fullmatch(r"mesi2-(big|little)-(.+)", parts[-1])
                core, workload = match.groups() if match else (None, None)
            ipc = number(row["ipc"])
            if core and workload and ipc is not None:
                selected.append((workload, core, ipc))

    if not selected:
        return False

    workloads = sorted({item[0] for item in selected})
    width = 0.36
    indexes = list(range(len(workloads)))
    for offset, core in ((-width / 2, "big"), (width / 2, "little")):
        values = [
            next(
                value
                for workload, item_core, value in selected
                if workload == item_workload and item_core == core
            )
            for item_workload in workloads
        ]
        plt.bar(
            [index + offset for index in indexes],
            values,
            width,
            label=core,
        )
    plt.xticks(indexes, workloads)
    plt.ylabel("IPC")
    plt.title("Big versus little core IPC")
    plt.legend()
    plt.tight_layout()
    plt.savefig(output, dpi=180)
    plt.close()
    return True


def plot_scheduler(rows, output, plt):
    selected = []
    for row in rows:
        parts = parse_experiment(row["experiment"])
        ticks = number(row["simTicks"])
        if len(parts) >= 2 and parts[0] == "scheduler" and ticks is not None:
            selected.append((parts[-1], ticks))
    if not selected:
        return False

    plt.bar([item[0] for item in selected], [item[1] for item in selected])
    plt.ylabel("simTicks")
    plt.title("Heterogeneous scheduler completion time")
    plt.xticks(rotation=35, ha="right")
    plt.tight_layout()
    plt.savefig(output, dpi=180)
    plt.close()
    return True


def plot_cache(rows, output, plt):
    selected = []
    for row in rows:
        parts = parse_experiment(row["experiment"])
        ticks = number(row["simTicks"])
        if len(parts) >= 2 and parts[0] == "cache" and ticks is not None:
            selected.append((parts[-1], ticks))
    if not selected:
        return False

    plt.bar([item[0] for item in selected], [item[1] for item in selected])
    plt.ylabel("simTicks")
    plt.title("Cache replacement and prefetch comparison")
    plt.xticks(rotation=25, ha="right")
    plt.tight_layout()
    plt.savefig(output, dpi=180)
    plt.close()
    return True


def plot_accelerator(rows, output, plt):
    selected = []
    for row in rows:
        parts = parse_experiment(row["experiment"])
        ticks = number(row["simTicks"])
        if len(parts) >= 2 and parts[0] == "accelerator" and ticks is not None:
            selected.append((parts[-1], ticks))
    if not selected:
        return False

    plt.bar([item[0] for item in selected], [item[1] for item in selected])
    plt.ylabel("simTicks")
    plt.title("Matrix multiplication CPU versus accelerator")
    plt.tight_layout()
    plt.savefig(output, dpi=180)
    plt.close()
    return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--summary",
        type=Path,
        default=PROJECT / "results" / "summary.csv",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=PROJECT / "results" / "figures",
    )
    args = parser.parse_args()

    rows = read_rows(args.summary)
    args.output.mkdir(parents=True, exist_ok=True)
    plt = setup_matplotlib()

    outputs = (
        (plot_single_core, "single-core-ipc.png"),
        (plot_scheduler, "scheduler-time.png"),
        (plot_cache, "cache-study.png"),
        (plot_accelerator, "accelerator-speedup.png"),
    )
    for plotter, filename in outputs:
        created = plotter(rows, args.output / filename, plt)
        if created:
            print(args.output / filename)


if __name__ == "__main__":
    main()

