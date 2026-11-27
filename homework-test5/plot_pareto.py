import argparse
import csv
import pathlib

import matplotlib.pyplot as plt


ROOT = pathlib.Path(__file__).resolve().parent


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--workload",
        choices=("daxpy", "bfs", "bubble"),
        default="bfs",
    )
    parser.add_argument(
        "--summary",
        type=pathlib.Path,
        default=ROOT / "results" / "summary.csv",
    )
    parser.add_argument(
        "--output",
        type=pathlib.Path,
        default=ROOT / "results" / "pareto.png",
    )
    return parser.parse_args()


def is_pareto(point, points):
    performance, area = point
    for other_performance, other_area in points:
        if other_performance == performance and other_area == area:
            continue
        if (
            other_performance >= performance
            and other_area <= area
            and (
                other_performance > performance
                or other_area < area
            )
        ):
            return False
    return True


def main():
    args = parse_args()
    with args.summary.open(encoding="utf-8-sig", newline="") as csv_file:
        rows = [
            row
            for row in csv.DictReader(csv_file)
            if row["workload"] == args.workload
        ]

    if not rows:
        raise ValueError(
            f"No {args.workload} results found in {args.summary}"
        )

    points = []
    for row in rows:
        performance = (
            float(row["speedup_vs_little"])
            if row["speedup_vs_little"]
            else 1.0
        )
        points.append(
            {
                "core": row["core"],
                "performance": performance,
                "area": float(row["area_score"]),
            }
        )

    frontier = [
        point
        for point in points
        if is_pareto(
            (point["performance"], point["area"]),
            [(p["performance"], p["area"]) for p in points],
        )
    ]
    frontier.sort(key=lambda point: point["performance"])

    args.output.parent.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(8, 5.5))

    for point in points:
        plt.scatter(
            point["performance"],
            point["area"],
            s=70,
        )
        plt.annotate(
            point["core"],
            (point["performance"], point["area"]),
            xytext=(6, 6),
            textcoords="offset points",
        )

    plt.plot(
        [point["performance"] for point in frontier],
        [point["area"] for point in frontier],
        linewidth=1.5,
        label="Pareto frontier",
    )
    plt.xlabel(f"Performance: speedup vs little ({args.workload})")
    plt.ylabel("Area score")
    plt.title("Experiment 5: area and performance trade-off")
    plt.grid(alpha=0.25)
    plt.legend()
    plt.tight_layout()
    plt.savefig(args.output, dpi=180)
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
