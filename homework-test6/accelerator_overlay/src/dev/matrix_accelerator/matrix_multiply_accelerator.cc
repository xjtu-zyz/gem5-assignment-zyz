#include "matrix_multiply_accelerator.hh"

#include <limits>

#include "base/logging.hh"
#include "debug/MatrixMultiplyAccelerator.hh"
#include "mem/packet_access.hh"
#include "sim/stats.hh"

namespace gem5
{

MatrixMultiplyAccelerator::AccelStats::AccelStats(
    statistics::Group *parent)
    : statistics::Group(parent, "matrix_accelerator"),
      ADD_STAT(commands, statistics::units::Count::get(),
               "Number of accelerator commands"),
      ADD_STAT(completed, statistics::units::Count::get(),
               "Number of completed matrix multiplications"),
      ADD_STAT(dmaReadBytes, statistics::units::Byte::get(),
               "Bytes read by accelerator DMA"),
      ADD_STAT(dmaWriteBytes, statistics::units::Byte::get(),
               "Bytes written by accelerator DMA")
{
}

MatrixMultiplyAccelerator::MatrixMultiplyAccelerator(const Params &params)
    : DmaDevice(params),
      pioAddr(params.pio_addr),
      pioSize(params.pio_size),
      pioDelay(params.pio_latency),
      matrixSize(params.matrix_size),
      matrixAAddr(params.matrix_a_addr),
      matrixBAddr(params.matrix_b_addr),
      matrixCAddr(params.matrix_c_addr),
      dmaDelay(params.dma_delay),
      computeLatency(params.compute_latency),
      dmaAEvent([this] { dmaReadDone(true); }, name() + ".dmaA"),
      dmaBEvent([this] { dmaReadDone(false); }, name() + ".dmaB"),
      computeEvent([this] { performMultiplication(); },
                   name() + ".compute"),
      writebackEvent([this] { writebackDone(); }, name() + ".writeback"),
      stats(this)
{
    panic_if(matrixSize == 0, "Matrix size must be positive\n");
    const auto elements = static_cast<size_t>(matrixSize) * matrixSize;
    panic_if(elements > std::numeric_limits<unsigned>::max(),
             "Matrix is too large for one vector\n");

    matrixA.resize(elements, 0);
    matrixB.resize(elements, 0);
    matrixC.resize(elements, 0);

    DPRINTF(MatrixMultiplyAccelerator,
            "Initialized %u x %u accelerator\n", matrixSize, matrixSize);
}

AddrRangeList
MatrixMultiplyAccelerator::getAddrRanges() const
{
    return { RangeSize(pioAddr, pioSize) };
}

Tick
MatrixMultiplyAccelerator::read(PacketPtr pkt)
{
    const Addr offset = pkt->getAddr() - pioAddr;
    const uint32_t value = readRegister(offset);
    DPRINTF(MatrixMultiplyAccelerator,
            "MMIO read offset=%#x value=%#x\n", offset, value);
    pkt->setUintX(value, byteOrder);
    pkt->makeResponse();
    return pioDelay;
}

Tick
MatrixMultiplyAccelerator::write(PacketPtr pkt)
{
    const Addr offset = pkt->getAddr() - pioAddr;
    const uint64_t value = pkt->getUintX(byteOrder);
    DPRINTF(MatrixMultiplyAccelerator,
            "MMIO write offset=%#x value=%#x\n", offset, value);
    writeRegister(offset, value);
    pkt->makeResponse();
    return pioDelay;
}

uint32_t
MatrixMultiplyAccelerator::readRegister(Addr offset) const
{
    switch (offset) {
      case Control:
        return 0;
      case Status:
      {
        uint32_t status = 0;
        if (busy) {
            status |= static_cast<uint32_t>(Busy);
        }
        if (completedFlag) {
            status |= static_cast<uint32_t>(Done);
        }
        if (errorFlag) {
            status |= static_cast<uint32_t>(Error);
        }
        return status;
      }
      case CommandCount:
        return static_cast<uint32_t>(commandCount);
      case MatrixSize:
        return matrixSize;
      default:
        panic("Unexpected accelerator read at offset %#x\n", offset);
    }
}

void
MatrixMultiplyAccelerator::writeRegister(Addr offset, uint64_t value)
{
    switch (offset) {
      case Control:
        if (value == 1) {
            startCommand();
        } else if (value != 0) {
            panic("Unsupported accelerator control value: %#x\n", value);
        }
        break;
      default:
        panic("Unexpected accelerator write at offset %#x\n", offset);
    }
}

void
MatrixMultiplyAccelerator::startCommand()
{
    if (busy) {
        errorFlag = true;
        warn("Accelerator command ignored while busy\n");
        return;
    }

    busy = true;
    completedFlag = false;
    errorFlag = false;
    aLoaded = false;
    bLoaded = false;
    commandCount++;
    stats.commands++;

    const int bytes = static_cast<int>(
        matrixSize * matrixSize * sizeof(uint32_t));

    dmaRead(
        matrixAAddr,
        bytes,
        &dmaAEvent,
        reinterpret_cast<uint8_t *>(matrixA.data()),
        dmaDelay
    );
    dmaRead(
        matrixBAddr,
        bytes,
        &dmaBEvent,
        reinterpret_cast<uint8_t *>(matrixB.data()),
        dmaDelay
    );

    DPRINTF(MatrixMultiplyAccelerator,
            "Started command %llu, DMA size %d bytes each\n",
            static_cast<unsigned long long>(commandCount), bytes);
}

void
MatrixMultiplyAccelerator::dmaReadDone(bool isA)
{
    if (isA) {
        aLoaded = true;
    } else {
        bLoaded = true;
    }
    stats.dmaReadBytes +=
        matrixSize * matrixSize * sizeof(uint32_t);

    DPRINTF(MatrixMultiplyAccelerator,
            "DMA read completed for matrix %c\n", isA ? 'A' : 'B');
    scheduleComputeIfReady();
}

void
MatrixMultiplyAccelerator::scheduleComputeIfReady()
{
    if (!aLoaded || !bLoaded || computeEvent.scheduled()) {
        return;
    }
    schedule(computeEvent, curTick() + computeLatency);
}

void
MatrixMultiplyAccelerator::performMultiplication()
{
    const size_t n = matrixSize;
    for (size_t i = 0; i < n; ++i) {
        for (size_t j = 0; j < n; ++j) {
            uint32_t sum = 0;
            for (size_t k = 0; k < n; ++k) {
                sum += matrixA[i * n + k] * matrixB[k * n + j];
            }
            matrixC[i * n + j] = sum;
        }
    }

    const int bytes = static_cast<int>(
        matrixSize * matrixSize * sizeof(uint32_t));
    dmaWrite(
        matrixCAddr,
        bytes,
        &writebackEvent,
        reinterpret_cast<uint8_t *>(matrixC.data()),
        dmaDelay
    );
    DPRINTF(MatrixMultiplyAccelerator,
            "Computation done; started result DMA write\n");
}

void
MatrixMultiplyAccelerator::writebackDone()
{
    stats.completed++;
    stats.dmaWriteBytes +=
        matrixSize * matrixSize * sizeof(uint32_t);
    busy = false;
    completedFlag = true;
    DPRINTF(MatrixMultiplyAccelerator, "Result writeback completed\n");
}

} // namespace gem5

