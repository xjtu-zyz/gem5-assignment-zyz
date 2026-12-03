"""Run the Experiment-six matrix-multiply CPU baseline or accelerator."""

import argparse
from pathlib import Path

import m5
from m5.objects import (
    AddrRange,
    DDR4_2400_8x8,
    MemCtrl,
    Process,
    RiscvO3CPU,
    RiscvTimingSimpleCPU,
    Root,
    SEWorkload,
    SrcClockDomain,
    System,
    SystemXBar,
    VoltageDomain,
)
from m5.objects.BranchPredictor import TournamentBP


HERE = Path(__file__).resolve().parent
ACCEL_ROOT = HERE
if not ACCEL_ROOT.exists():
    ACCEL_ROOT = HERE.parent / "accelerator_overlay"


def parse_args():
    parser = argparse.ArgumentParser(
        description="Experiment 6: CPU versus matrix accelerator"
    )
    parser.add_argument(
        "--mode",
        choices=("accelerator", "cpu"),
        required=True,
    )
    parser.add_argument(
        "--cpu",
        choices=("timing", "o3"),
        default="o3",
        help="CPU that launches and polls the accelerator or runs CPU baseline",
    )
    parser.add_argument(
        "--binary",
        type=Path,
        help="Default binary is selected from --mode",
    )
    parser.add_argument("--matrix-size", type=int, default=64)
    parser.add_argument("--compute-latency", default="100us")
    parser.add_argument("--control-address", default="0x40000000")
    return parser.parse_args()


if __name__ == "__m5_main__":
    args = parse_args()

    default_binary = (
        ACCEL_ROOT / "workloads" /"matmul-accel"/ "matmul_accelerator"
        if args.mode == "accelerator"
        else ACCEL_ROOT / "workloads" /"matmul-accel"/ "matmul_cpu"
    )
    binary = (args.binary or default_binary).resolve()
    if not binary.exists():
        raise FileNotFoundError(binary)

    system = System()
    system.workload = SEWorkload.init_compatible(str(binary))
    system.voltage_domain = VoltageDomain()
    system.clk_domain = SrcClockDomain(
        clock="2GHz",
        voltage_domain=system.voltage_domain,
    )
    system.mem_mode = "timing"
    system.mem_ranges = [AddrRange("512MiB")]

    system.cpu = (
        RiscvO3CPU() if args.cpu == "o3" else RiscvTimingSimpleCPU()
    )
    if args.cpu == "o3":
        system.cpu.fetchWidth = 8
        system.cpu.decodeWidth = 8
        system.cpu.renameWidth = 8
        system.cpu.issueWidth = 8
        system.cpu.wbWidth = 8
        system.cpu.commitWidth = 8
        system.cpu.numROBEntries = 256
        system.cpu.branchPred = TournamentBP()

    system.membus = SystemXBar()
    system.cpu.icache_port = system.membus.cpu_side_ports
    system.cpu.dcache_port = system.membus.cpu_side_ports
    system.cpu.createInterruptController()

    system.mem_ctrl = MemCtrl()
    system.mem_ctrl.dram = DDR4_2400_8x8()
    system.mem_ctrl.dram.range = system.mem_ranges[0]
    system.mem_ctrl.port = system.membus.mem_side_ports
    system.system_port = system.membus.cpu_side_ports

    if args.mode == "accelerator":
        from m5.objects import MatrixMultiplyAccelerator

        system.accelerator = MatrixMultiplyAccelerator(
            pio_addr=int(args.control_address, 0),
            matrix_size=args.matrix_size,
            compute_latency=args.compute_latency,
        )
        # pio is a response port (device slave), while dma is a request port
        # (device master). They must connect to opposite sides of the bus.
        system.accelerator.pio = system.membus.mem_side_ports
        system.accelerator.dma = system.membus.cpu_side_ports

    process = Process()
    process.executable = str(binary)
    process.cmd = [str(binary), str(args.matrix_size)]

    system.cpu.workload = process
    system.cpu.createThreads()

    root = Root(full_system=False, system=system)

    # 必须先完成实例化
    m5.instantiate()

    # 实例化后再建立页表映射
    matrix_bytes = args.matrix_size * args.matrix_size * 4

    for address in (0x08000000, 0x0C000000, 0x10000000):
        if address + matrix_bytes > system.mem_ranges[0].size():
            raise ValueError(
                "matrix buffers exceed the configured physical memory range"
            )

        process.map(
            address,
            address,
            matrix_bytes,
            cacheable=False,
        )

    control_address = int(args.control_address, 0)
    process.map(
        control_address,
        control_address,
        4096,
        cacheable=False,
    )

    print(f"Starting {args.mode} matrix benchmark", flush=True)
    exit_event = m5.simulate()

    print(f"Exited because: {exit_event.getCause()}")

