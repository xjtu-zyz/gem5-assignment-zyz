# 手动运行核心/工作负载组合 
import argparse

from components.boards import HW3RISCVBoard
from components.cache_hierarchies import HW3MESICache
from components.memories import HW3DDR4
from components.processors import (
    HW3BigCore,
    HW3LittleCore,
    HW3MediumCore0,
    HW3MediumCore1,
    HW3MediumCore2,
    HW3MediumCore3,
)

from gem5.simulate.simulator import Simulator
from workloads.bfs_workload import BFSWorkload
from workloads.bubble_workload import BubbleWorkload
from workloads.daxpy_workload import DAXPYWorkload
from workloads.roi_manager import exit_event_handler

CPU_TYPES = {
    "big": HW3BigCore,
    "little": HW3LittleCore,
    "medium0": HW3MediumCore0,
    "medium1": HW3MediumCore1,
    "medium2": HW3MediumCore2,
    "medium3": HW3MediumCore3,
}

WORKLOAD_TYPES = {
    "daxpy": DAXPYWorkload,
    "bfs": BFSWorkload,
    "bubble": BubbleWorkload,
}

# 为了便利地更换CPUcore和工作负载，定义以下函数
def parse_args():
    parser = argparse.ArgumentParser(
        description="Experiment 5: out-of-order core comparison"
    )
    parser.add_argument("--core", choices=CPU_TYPES, required=True)
    parser.add_argument("--workload", choices=WORKLOAD_TYPES, required=True)
    return parser.parse_args()


# 实例化模型对象
if __name__ == "__m5_main__":
    args = parse_args()

    cpu = CPU_TYPES[args.core]()
    cache = HW3MESICache()
    memory = HW3DDR4()
    board = HW3RISCVBoard(
        clk_freq="2GHz", processor=cpu, cache_hierarchy=cache, memory=memory
    )

    # 设置工作负载
    workload = WORKLOAD_TYPES[args.workload]()
    board.set_se_binary_workload(workload)

    #创建模拟器对象
    simulator = Simulator(board=board, full_system=False, on_exit_event=exit_event_handler)
    simulator.run()
    print("Finished simulation.")

