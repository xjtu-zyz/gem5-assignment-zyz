# Copyright (c) 2022 The Regents of the University of California
# All rights reserved.
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions are
# met: redistributions of source code must retain the above copyright
# notice, this list of conditions and the following disclaimer;
# redistributions in binary form must reproduce the above copyright
# notice, this list of conditions and the following disclaimer in the
# documentation and/or other materials provided with the distribution;
# neither the name of the copyright holders nor the names of its
# contributors may be used to endorse or promote products derived from
# this software without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
# "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
# LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR
# A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT
# OWNER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL,
# SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT
# LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE,
# DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY
# THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
# (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
# OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

from gem5.isas import ISA
from gem5.components.processors.cpu_types import CPUTypes
from gem5.components.processors.simple_processor import SimpleProcessor

# HW0TimingSimpleCPU models a single core CPU with support for the RISC-V
# instruction set architecture (ISA). This model extends SimpleProcessor class
# from gem5's standard librabry. Please refer to
#     gem5/src/python/gem5/components/processors/simple_processor.py
# for more documentation.
# Below is the function signature for the constructor of SimpleProcessor class.

# class SimpleProcessor(BaseCPUProcessor):
#     def __init__(
#         self, cpu_type: CPUTypes, num_cores: int, isa: Optional[ISA] = None
#     )

# CPUTypes.TIMING refers to TimingSimpleCPU which is an internal CPU model in
# gem5. Please refer to
#     https://www.gem5.org/documentation/general_docs/cpu_models/SimpleCPU
# to learn more about TimingSimpleCPU and other SimpleCPU models.


class HW0TimingSimpleCPU(SimpleProcessor):
    def __init__(self):
        super().__init__(cpu_type=CPUTypes.TIMING, num_cores=1, isa=ISA.RISCV)

class HW1TimingSimpleCPU(SimpleProcessor):
    def __init__(self):
        super().__init__(cpu_type=CPUTypes.TIMING, num_cores=1, isa=ISA.RISCV)

class HW1MinorCPU(SimpleProcessor):
    def __init__(self):
        super().__init__(cpu_type=CPUTypes.MINOR, num_cores=1, isa=ISA.RISCV)

class HW2TimingSimpleCPU(SimpleProcessor):
    def __init__(self):
        super().__init__(cpu_type=CPUTypes.TIMING, num_cores=1, isa=ISA.RISCV)


# HW2MinorCPU(
#     int_issue_latency=1,
#     int_operation_latency=1,
#     fp_issue_latency=1,
#     fp_operation_latency=6,
# )

from gem5.components.processors.base_cpu_core import BaseCPUCore
from gem5.components.processors.base_cpu_processor import BaseCPUProcessor
from m5.objects import (
    MinorDefaultFloatSimdFU,
    MinorDefaultIntDivFU,
    MinorDefaultIntFU,
    MinorDefaultIntMulFU,
    MinorDefaultMemFU,
    MinorDefaultMiscFU,
    MinorFUPool,
    RiscvO3CPU,
    RiscvMinorCPU,
)
from m5.objects.BranchPredictor import TournamentBP


class HW2FloatSIMDFU(MinorDefaultFloatSimdFU):
    def __init__(self, operation_latency: int, issue_latency: int):
        super().__init__()
        self.opLat = operation_latency
        self.issueLat = issue_latency


class HW2IntFU(MinorDefaultIntFU):
    def __init__(self, operation_latency: int, issue_latency: int):
        super().__init__()
        self.opLat = operation_latency
        self.issueLat = issue_latency

# MinorCPU 的默认功能单元池
# 包括两个整数运算单元、一个浮点运算单元和一个SIMD单元
class HW2MinorFUPool(MinorFUPool):
    def __init__(
        self,
        int_operation_latency: int,
        int_issue_latency: int,
        fp_operation_latency: int,
        fp_issue_latency: int,
    ):
        super().__init__()
        self.funcUnits = [
            HW2IntFU(int_operation_latency, int_issue_latency),
            HW2IntFU(int_operation_latency, int_issue_latency),
            MinorDefaultIntMulFU(),
            MinorDefaultIntDivFU(),
            MinorDefaultMemFU(),
            MinorDefaultMiscFU(),
            HW2FloatSIMDFU(fp_operation_latency, fp_issue_latency),
        ]


class HW2MinorCore(RiscvMinorCPU):
    def __init__(
        self,
        int_operation_latency: int,
        int_issue_latency: int,
        fp_operation_latency: int,
        fp_issue_latency: int,
    ):
        super().__init__()
        self.executeFuncUnits = HW2MinorFUPool(
            int_operation_latency,
            int_issue_latency,
            fp_operation_latency,
            fp_issue_latency,
        )

# 整数发射延迟int_issue_latency
# 整数运算延迟int_operation_latency
# 浮点发射延迟fp_issue_latency
# 浮点运算延迟fp_operation_latency
class HW2MinorCPU(BaseCPUProcessor):
    def __init__(
        self,
        int_issue_latency: int = 1,
        int_operation_latency: int = 4,
        fp_issue_latency: int = 1,
        fp_operation_latency: int = 8,
    ):
        core = BaseCPUCore(
            HW2MinorCore(
                int_operation_latency,
                int_issue_latency,
                fp_operation_latency,
                fp_issue_latency,
            ),
            ISA.RISCV,
        )
        super().__init__([core])


class HW3O3Core(RiscvO3CPU):
    """Single RISC-V out-of-order core used by all experiment-five designs."""

    def __init__(
        self,
        width: int,
        rob_size: int,
        num_int_regs: int,
        num_fp_regs: int,
    ):
        super().__init__()

        self.fetchWidth = width
        self.decodeWidth = width
        self.renameWidth = width
        self.issueWidth = width
        self.wbWidth = width
        self.commitWidth = width

        self.numROBEntries = rob_size
        self.numPhysIntRegs = num_int_regs
        self.numPhysFloatRegs = num_fp_regs

        self.LQEntries = 128
        self.SQEntries = 128
        self.branchPred = TournamentBP()


class HW3O3CPU(BaseCPUProcessor):
    """Base O3 processor and the area model required by experiment five."""

    def __init__(
        self,
        width: int,
        rob_size: int,
        num_int_regs: int,
        num_fp_regs: int,
    ):
        core = BaseCPUCore(
            HW3O3Core(
                width=width,
                rob_size=rob_size,
                num_int_regs=num_int_regs,
                num_fp_regs=num_fp_regs,
            ),
            ISA.RISCV,
        )
        super().__init__([core])

        self._width = width
        self._rob_size = rob_size
        self._num_int_regs = num_int_regs
        self._num_fp_regs = num_fp_regs

    def get_area_score(self):
        width = self._width
        rob_size = self._rob_size
        regs = self._num_int_regs + self._num_fp_regs

        return (
            2 * width * width * rob_size
            + width * width * regs
            + 4 * width
            + 2 * rob_size
            + regs
        )

# 面积分数=175208
class HW3BigCore(HW3O3CPU):
    def __init__(self):
        super().__init__(
            width=12,
            rob_size=352,
            num_int_regs=280,
            num_fp_regs=224,
        )
# 简写方法
# class HW3BigCore(HW3O3CPU):
#     def __init__(self):
#         super().__init__(12, 352, 280, 224)


# 面积分数=8312
class HW3LittleCore(HW3O3CPU):
    def __init__(self):
        super().__init__(
            width=4,
            rob_size=152,
            num_int_regs=100,
            num_fp_regs=84,
        )

# 面积分数=14996
class HW3MediumCore0(HW3O3CPU):
    def __init__(self):
        super().__init__(
            width=5,
            rob_size=180,
            num_int_regs=120,
            num_fp_regs=96,
        )

# 面积分数=24148
class HW3MediumCore1(HW3O3CPU):
    def __init__(self):
        super().__init__(
            width=6,
            rob_size=200,
            num_int_regs=140,
            num_fp_regs=112,
        )

# 面积分数=52292
class HW3MediumCore2(HW3O3CPU):
    def __init__(self):
        super().__init__(
            width=8,
            rob_size=240,
            num_int_regs=180,
            num_fp_regs=144,
        )

# 面积分数=78428
class HW3MediumCore3(HW3O3CPU):
    def __init__(self):
        super().__init__(
            width=9,
            rob_size=280,
            num_int_regs=220,
            num_fp_regs=176,
        )
