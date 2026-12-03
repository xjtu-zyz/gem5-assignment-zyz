#ifndef __MATRIX_MULTIPLY_ACCELERATOR_HH__
#define __MATRIX_MULTIPLY_ACCELERATOR_HH__

#include <cstdint>
#include <vector>

#include "base/statistics.hh"
#include "dev/dma_device.hh"
#include "dev/io_device.hh"
#include "params/MatrixMultiplyAccelerator.hh"

namespace gem5
{

class MatrixMultiplyAccelerator : public DmaDevice
{
  public:
    PARAMS(MatrixMultiplyAccelerator);
    MatrixMultiplyAccelerator(const Params &params);

    AddrRangeList getAddrRanges() const override;
    Tick read(PacketPtr pkt) override;
    Tick write(PacketPtr pkt) override;

  private:
    enum Register : Addr
    {
        Control = 0x00,
        Status = 0x04,
        CommandCount = 0x08,
        MatrixSize = 0x0C,
    };

    enum StatusBits : uint32_t
    {
        Busy = 0x1,
        Done = 0x2,
        Error = 0x4,
    };

    struct AccelStats : public statistics::Group
    {
        AccelStats(statistics::Group *parent);

        statistics::Scalar commands;
        statistics::Scalar completed;
        statistics::Scalar dmaReadBytes;
        statistics::Scalar dmaWriteBytes;
    };

    const Addr pioAddr;
    const Addr pioSize;
    const Tick pioDelay;
    const unsigned matrixSize;
    const Addr matrixAAddr;
    const Addr matrixBAddr;
    const Addr matrixCAddr;
    const Tick dmaDelay;
    const Tick computeLatency;
    const ByteOrder byteOrder = ByteOrder::little;

    std::vector<uint32_t> matrixA;
    std::vector<uint32_t> matrixB;
    std::vector<uint32_t> matrixC;

    EventFunctionWrapper dmaAEvent;
    EventFunctionWrapper dmaBEvent;
    EventFunctionWrapper computeEvent;
    EventFunctionWrapper writebackEvent;

    bool aLoaded = false;
    bool bLoaded = false;
    bool busy = false;
    bool completedFlag = false;
    bool errorFlag = false;
    uint64_t commandCount = 0;

    AccelStats stats;

    void startCommand();
    void dmaReadDone(bool isA);
    void scheduleComputeIfReady();
    void performMultiplication();
    void writebackDone();
    uint32_t readRegister(Addr offset) const;
    void writeRegister(Addr offset, uint64_t value);
};

} // namespace gem5

#endif // __MATRIX_MULTIPLY_ACCELERATOR_HH__

