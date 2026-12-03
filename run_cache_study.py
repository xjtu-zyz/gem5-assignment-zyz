"""Classic L1/L2/L3 cache study for Experiment six.

This legacy m5.objects configuration uses classic caches so replacement policy
and prefetcher changes apply directly to L1D.  All other workloads use the Ruby
MESI configurations and therefore model coherence between cores.
"""

import argparse
from pathlib import Path

import m5
from m5.objects import (
    AddrRange,
    Cache,
    DDR4_2400_8x8,
    L2XBar,
    LFURP,
    LRURP,
    MemCtrl,
    Process,
    RiscvO3CPU,
    Root,
    SEWorkload,
    SrcClockDomain,
    StridePrefetcher,
    System,
    SystemXBar,
    VoltageDomain,
)
from m5.objects.BranchPredictor import TournamentBP


def parse_args():
    parser = argparse.ArgumentParser(
        description="Experiment 6: L1/L2/L3 replacement and prefetch study"
    )
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument(
        "--arguments",
        nargs="*",
        default=[],
        help="Arguments forwarded to the workload",
    )
    parser.add_argument(
        "--replacement",
        choices=("LRU", "LFU"),
        default="LRU",
    )
    parser.add_argument(
        "--prefetch",
        choices=("none", "stride"),
        default="none",
    )
    parser.add_argument("--l1-size", default="32KiB")
    parser.add_argument("--l2-size", default="256KiB")
    parser.add_argument("--l3-size", default="2MiB")
    return parser.parse_args()


def replacement_policy(name):
    return LRURP() if name == "LRU" else LFURP()


def make_cache(size, assoc, replacement, prefetch=False):
    cache = Cache(
        size=size,
        assoc=assoc,
        tag_latency=2,
        data_latency=2,
        response_latency=2,
        mshrs=16,
        tgts_per_mshr=8,
        write_buffers=8,
        replacement_policy=replacement_policy(replacement),
    )
    if prefetch:
        cache.prefetcher = StridePrefetcher(
            degree=4,
            latency=1,
            prefetch_on_access=True,
        )
    return cache


if __name__ == "__m5_main__":
    args = parse_args()
    binary = args.binary.resolve()
    if not binary.exists():
        raise FileNotFoundError(binary)

    system = System()
    system.workload = SEWorkload.init_compatible(str(binary))
    system.clk_domain = SrcClockDomain(
        clock="2GHz", voltage_domain=VoltageDomain()
    )
    system.mem_mode = "timing"
    system.mem_ranges = [AddrRange("1GiB")]

    system.cpu = RiscvO3CPU()
    system.cpu.fetchWidth = 8
    system.cpu.decodeWidth = 8
    system.cpu.renameWidth = 8
    system.cpu.issueWidth = 8
    system.cpu.wbWidth = 8
    system.cpu.commitWidth = 8
    system.cpu.numROBEntries = 256
    system.cpu.branchPred = TournamentBP()

    system.l1d = make_cache(
        args.l1_size,
        8,
        args.replacement,
        args.prefetch == "stride",
    )
    system.l1i = make_cache(args.l1_size, 8, args.replacement)
    system.l2 = make_cache(args.l2_size, 8, args.replacement)
    system.l3 = make_cache(args.l3_size, 16, args.replacement)

    system.l1_l2_bus = L2XBar()
    system.l2_l3_bus = L2XBar()
    system.membus = SystemXBar()

    system.cpu.icache_port = system.l1i.cpu_side
    system.cpu.dcache_port = system.l1d.cpu_side
    system.l1i.mem_side = system.l1_l2_bus.cpu_side_ports
    system.l1d.mem_side = system.l1_l2_bus.cpu_side_ports
    system.l2.cpu_side = system.l1_l2_bus.mem_side_ports
    system.l2.mem_side = system.l2_l3_bus.cpu_side_ports
    system.l3.cpu_side = system.l2_l3_bus.mem_side_ports
    system.l3.mem_side = system.membus.cpu_side_ports

    system.mem_ctrl = MemCtrl()
    system.mem_ctrl.dram = DDR4_2400_8x8()
    system.mem_ctrl.port = system.membus.mem_side_ports
    system.system_port = system.membus.cpu_side_ports

    process = Process()
    process.executable = str(binary)
    process.cmd = [str(binary), *args.arguments]
    system.cpu.workload = process
    system.cpu.createInterruptController()
    system.cpu.createThreads()

    root = Root(full_system=False, system=system)
    m5.instantiate()
    exit_event = m5.simulate()
    print(f"Exited because: {exit_event.getCause()}")

