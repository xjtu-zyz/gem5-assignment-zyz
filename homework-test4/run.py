from components.boards import HW2RISCVBoard
from components.processors import HW2TimingSimpleCPU
from components.processors import HW2MinorCPU
from components.cache_hierarchies import HW2MESITwoLevelCache
from components.memories import HW2DDR3_1600_8x8                        # 导入模型

from workloads.hello_world_workload import HelloWorldWorkload           # 导入工作负载
from workloads.daxpy_workload import DAXPYWorkload                      # 导入工作负载
from workloads.roi_manager import exit_event_handler                    # 导入工作负载
from gem5.simulate.simulator import Simulator                           # 导入模拟器/src/python/gem5


# 实例化模型对象
if __name__ == "__m5_main__":
    cpu = HW2MinorCPU()
    cache = HW2MESITwoLevelCache()
    memory = HW2DDR3_1600_8x8()
    board = HW2RISCVBoard(
        clk_freq="4GHz", processor=cpu, cache_hierarchy=cache, memory=memory
    )

    # 设置工作负载
    # daxpy_workload = DAXPYWorkload()
    # board.set_se_binary_workload(daxpy_workload)
    # 第二个程序
    workload = HelloWorldWorkload()
    board.set_se_binary_workload(workload)

    #创建模拟器对象
    simulator = Simulator(board=board, full_system=False, on_exit_event=exit_event_handler)
    simulator.run()
    print("Finished simulation.")
