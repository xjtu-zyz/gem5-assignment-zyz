CROSS_COMPILE ?= riscv64-linux-gnu-
CC := $(CROSS_COMPILE)gcc
GEM5_ROOT ?= /root/gem5
CFLAGS := -O2 -static -DGEM5 -I$(GEM5_ROOT)/include
M5_LIB := -L$(GEM5_ROOT)/util/m5/build/riscv/out -lm5

.PHONY: all clean

all: matmul_accelerator matmul_cpu

matmul_accelerator: matmul_accelerator.c
	$(CC) $(CFLAGS) -o $@ $< $(M5_LIB)

matmul_cpu: matmul_cpu.c
	$(CC) $(CFLAGS) -o $@ $< $(M5_LIB)

clean:
	rm -f matmul_accelerator matmul_cpu

