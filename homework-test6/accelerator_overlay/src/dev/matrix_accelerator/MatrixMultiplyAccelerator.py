from m5.objects.Device import DmaDevice
from m5.params import Param


class MatrixMultiplyAccelerator(DmaDevice):
    """DMA-backed uint32 matrix-multiply accelerator."""

    type = "MatrixMultiplyAccelerator"
    cxx_header = (
        "dev/matrix_accelerator/matrix_multiply_accelerator.hh"
    )
    cxx_class = "gem5::MatrixMultiplyAccelerator"

    pio_addr = Param.Addr("Memory-mapped control/status registers")
    pio_size = Param.Addr(0x1000, "MMIO aperture size")
    pio_latency = Param.Latency("10ns", "MMIO register latency")

    matrix_size = Param.Unsigned(64, "Square matrix dimension")
    matrix_a_addr = Param.Addr(0x08000000, "Physical address of matrix A")
    matrix_b_addr = Param.Addr(0x0C000000, "Physical address of matrix B")
    matrix_c_addr = Param.Addr(0x10000000, "Physical address of matrix C")

    dma_delay = Param.Latency(
        "0ns", "Extra delay attached to each DMA transfer"
    )
    compute_latency = Param.Latency(
        "100us", "Modeled accelerator compute latency"
    )

