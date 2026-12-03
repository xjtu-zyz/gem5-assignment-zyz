#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#include "gem5/m5ops.h"

#define CONTROL_ADDR 0x40000000UL
#define MATRIX_A_ADDR 0x08000000UL
#define MATRIX_B_ADDR 0x0C000000UL
#define MATRIX_C_ADDR 0x10000000UL

#define STATUS_BUSY 0x1
#define STATUS_DONE 0x2
#define STATUS_ERROR 0x4

int main(int argc, char **argv)
{
    const uint32_t n = argc > 1 ? (uint32_t)strtoul(argv[1], NULL, 10) : 64;
    volatile uint32_t *control = (volatile uint32_t *)CONTROL_ADDR;
    volatile uint32_t *status = control + 1;
    volatile uint32_t *matrix_a = (volatile uint32_t *)MATRIX_A_ADDR;
    volatile uint32_t *matrix_b = (volatile uint32_t *)MATRIX_B_ADDR;
    volatile uint32_t *matrix_c = (volatile uint32_t *)MATRIX_C_ADDR;

    for (uint32_t i = 0; i < n; ++i) {
        for (uint32_t j = 0; j < n; ++j) {
            const uint32_t index = i * n + j;
            matrix_a[index] = i + j + 1;
            matrix_b[index] = (i ^ j) + 1;
            matrix_c[index] = 0;
        }
    }

    m5_work_begin(0, 0);
    *control = 1;
    while (!(*status & STATUS_DONE)) {
        if (*status & STATUS_ERROR) {
            fprintf(stderr, "accelerator reported an error\n");
            return 1;
        }
    }
    m5_work_end(0, 0);

    uint64_t checksum = 0;
    for (uint32_t i = 0; i < n * n; ++i) {
        checksum += matrix_c[i];
    }
    printf("accelerator matrix size=%u checksum=%llu\n",
           n, (unsigned long long)checksum);
    return 0;
}

