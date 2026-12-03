"""Cache hierarchies and memory used by experiment six."""

from gem5.components.cachehierarchies.ruby.mesi_two_level_cache_hierarchy import (
    MESITwoLevelCacheHierarchy,
)
from gem5.components.memory.dram_interfaces.ddr4 import DDR4_2400_8x8
from gem5.components.memory.memory import ChanneledMemory


class HW6MESITwoLevel(MESITwoLevelCacheHierarchy):
    def __init__(self):
        super().__init__(
            l1i_size="32KiB",
            l1i_assoc=4,
            l1d_size="32KiB",
            l1d_assoc=4,
            l2_size="512KiB",
            l2_assoc=8,
            num_l2_banks=4,
        )


class HW6DDR4(ChanneledMemory):
    def __init__(self):
        super().__init__(
            dram_interface_class=DDR4_2400_8x8,
            num_channels=2,
            interleaving_size=128,
            size="2GiB",
        )


def build_cache_hierarchy(cache_level):
    if cache_level == 2:
        return HW6MESITwoLevel()
    if cache_level == 3:
        # Import only for a three-level build because this module checks the
        # compiled Ruby protocol during import.
        from gem5.components.cachehierarchies.ruby.mesi_three_level_cache_hierarchy import (
            MESIThreeLevelCacheHierarchy,
        )

        return MESIThreeLevelCacheHierarchy(
            l1i_size="32KiB",
            l1i_assoc=4,
            l1d_size="32KiB",
            l1d_assoc=4,
            l2_size="256KiB",
            l2_assoc=8,
            l3_size="2MiB",
            l3_assoc=16,
            num_l3_banks=4,
        )
    raise ValueError(
        f"cache_level must be 2 or 3, but received {cache_level!r}"
    )
