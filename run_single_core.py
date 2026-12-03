"""Run one Experiment-six workload on one big or little core."""

import argparse
import sys
from pathlib import Path

# These scripts live in the project root. Keep that directory available so
# gem5 can import both components/ and workloads/ from any launch directory.
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

from components.hw6_cache import HW6DDR4, build_cache_hierarchy
from components.hw6_processors import (
    HW6BigProcessor,
    HW6LittleProcessor,
)
from gem5.components.boards.simple_board import SimpleBoard
from gem5.simulate.simulator import Simulator
from workloads.roi_manager import exit_event_handler
from workload_utils import as_binary_resource, get_task


CPU_TYPES = {
    "big": HW6BigProcessor,
    "little": HW6LittleProcessor,
}


def parse_args():
    parser = argparse.ArgumentParser(
        description="Experiment 6: one-workload big/little comparison"
    )
    parser.add_argument("--core", choices=CPU_TYPES, required=True)
    parser.add_argument(
        "--workload",
        choices=("matmul", "bfs", "bubble"),
        required=True,
    )
    parser.add_argument("--cache-level", type=int, choices=(2, 3), default=2)
    parser.add_argument("--matrix-size", type=int, default=64)
    return parser.parse_args()


if __name__ == "__m5_main__":
    args = parse_args()
    task = get_task(args.workload, args.matrix_size)

    board = SimpleBoard(
        clk_freq="2GHz",
        processor=CPU_TYPES[args.core](),
        memory=HW6DDR4(),
        cache_hierarchy=build_cache_hierarchy(args.cache_level),
    )
    board.set_se_binary_workload(
        as_binary_resource(task),
        arguments=list(task.arguments),
    )

    simulator = Simulator(
        board=board,
        on_exit_event=exit_event_handler,
    )
    simulator.run()
    print("Finished simulation.")
