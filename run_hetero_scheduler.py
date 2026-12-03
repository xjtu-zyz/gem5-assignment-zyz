"""Run two workloads concurrently on big/little cores.

The selected policy is the same cross-layer policy described in
workload_utils.scheduled_workloads. Use --mapping swapped as the control group.
"""

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

from components.hw6_cache import HW6DDR4, build_cache_hierarchy
from components.hw6_processors import HW6HeterogeneousProcessor
from gem5.components.boards.simple_board import SimpleBoard
from gem5.simulate.simulator import Simulator
from workload_utils import (
    as_binary_resource,
    get_task,
    scheduled_workloads,
)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Experiment 6: heterogeneous scheduling"
    )
    parser.add_argument(
        "--task0",
        choices=("matmul", "bfs", "bubble"),
        required=True,
    )
    parser.add_argument(
        "--task1",
        choices=("matmul", "bfs", "bubble"),
        required=True,
    )
    parser.add_argument(
        "--mapping",
        choices=("policy", "swapped"),
        default="policy",
    )
    parser.add_argument("--cache-level", type=int, choices=(2, 3), default=2)
    parser.add_argument("--matrix-size", type=int, default=64)
    return parser.parse_args()


if __name__ == "__m5_main__":
    args = parse_args()
    task0 = get_task(args.task0, args.matrix_size)
    task1 = get_task(args.task1, args.matrix_size)
    tasks = {task0.name: task0, task1.name: task1}

    big_task, little_task = scheduled_workloads(task0.name, task1.name)
    if args.mapping == "policy":
        ordered_names = [big_task, little_task]
    else:
        ordered_names = [little_task, big_task]
    ordered_tasks = [tasks[name] for name in ordered_names]

    board = SimpleBoard(
        clk_freq="2GHz",
        processor=HW6HeterogeneousProcessor(),
        memory=HW6DDR4(),
        cache_hierarchy=build_cache_hierarchy(args.cache_level),
    )

    board.set_se_multi_binary_workload(
        binaries=[as_binary_resource(task) for task in ordered_tasks],
        arguments=[list(task.arguments) for task in ordered_tasks],
        exit_on_work_items=False,
    )

    print(
        "Schedule: "
        + ", ".join(
            f"core{index}={task.name}"
            for index, task in enumerate(ordered_tasks)
        ),
        flush=True,
    )

    simulator = Simulator(board=board)
    simulator.run()
    print("Finished simulation.")

