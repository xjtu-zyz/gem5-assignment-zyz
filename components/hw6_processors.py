"""Experiment-six CPU definitions.

The large core is an out-of-order core.  The small core is an in-order
MinorCPU.  They are wrapped in gem5's BaseCPUCore so that one processor can
contain both types.
"""

from gem5.components.processors.base_cpu_core import BaseCPUCore
from gem5.components.processors.base_cpu_processor import BaseCPUProcessor
from gem5.isas import ISA
from m5.objects import RiscvMinorCPU, RiscvO3CPU
from m5.objects.BranchPredictor import TournamentBP


class HW6BigCore(RiscvO3CPU):
    """12-wide out-of-order core used for compute-intensive work."""

    def __init__(self):
        super().__init__()
        self.fetchWidth = 12
        self.decodeWidth = 12
        self.renameWidth = 12
        self.issueWidth = 12
        self.wbWidth = 12
        self.commitWidth = 12
        self.numROBEntries = 352
        self.numPhysIntRegs = 280
        self.numPhysFloatRegs = 224
        self.LQEntries = 128
        self.SQEntries = 128
        self.branchPred = TournamentBP()


class HW6LittleCore(RiscvMinorCPU):
    """Narrow in-order core used for branch-heavy or background work."""

    def __init__(self):
        super().__init__()
        self.fetch1FetchLimit = 1
        self.decodeInputWidth = 2
        self.executeInputWidth = 2
        self.executeIssueLimit = 2
        self.executeCommitLimit = 2


class HW6BigProcessor(BaseCPUProcessor):
    def __init__(self):
        super().__init__([BaseCPUCore(HW6BigCore(), ISA.RISCV)])


class HW6LittleProcessor(BaseCPUProcessor):
    def __init__(self):
        super().__init__([BaseCPUCore(HW6LittleCore(), ISA.RISCV)])


class HW6HeterogeneousProcessor(BaseCPUProcessor):
    """Two-core system: core 0 is big, core 1 is little.

    gem5's standard library documents heterogeneous processor mixtures as
    experimental.  This wrapper follows the documented BaseCPUProcessor API.
    """

    def __init__(self):
        super().__init__(
            [
                BaseCPUCore(HW6BigCore(), ISA.RISCV),
                BaseCPUCore(HW6LittleCore(), ISA.RISCV),
            ]
        )

