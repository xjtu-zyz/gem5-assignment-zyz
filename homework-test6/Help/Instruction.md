# 实验六运行说明

## 1. 目录说明

```text
6-实验六/
├── Instruction.md
├── 实验六完成步骤.md
├── 实验六问题作答模板.md
├── run_protocol_compare.sh
├── gem5-assignment-zyz/
│   └── homework-test6/
│       ├── components/
│       │   ├── hw6_processors.py
│       │   └── hw6_cache.py
│       ├── run_single_core.py
│       ├── run_hetero_scheduler.py
│       ├── run_cache_study.py
│       ├── run_accelerator.py
│       ├── run_experiments.py
│       ├── collect_stats.py
│       └── plot_results.py
└── accelerator_overlay/
    ├── src/dev/matrix_accelerator/
    ├── workloads/
    └── install_overlay.sh
```

`gem5-assignment-zyz` 是实验五作业包的完整副本。实验六新增代码全部位于
`homework-test6`，因此不会覆盖实验二至实验五文件。

## 2. 运行环境

`gem5.opt` 是 Linux x86-64 ELF 文件。以下命令应在 Linux、WSL 或服务器中
执行，不能在 Windows PowerShell 中直接运行。

假设目录位置如下：

```text
/root/cssys/gem5                        # gem5 源码和构建
/root/gem5-assignment-zyz               # 本实验工作副本
```

把路径替换成实际路径后，先设置变量：

```bash
export GEM5_ROOT=/root/cssys/gem5
export EXP6_ROOT=/root/gem5-assignment-zyz
cd "$EXP6_ROOT"
```

实验五已经使用的 `build/RISCV/gem5.opt` 通常由以下协议构建：

```bash
cd "$GEM5_ROOT"
scons build/RISCV/gem5.opt -j"$(nproc)" PROTOCOL=MESI_Two_Level
```

如果当前构建目录已经存在，先不要重复构建。可在
`gem5/build/RISCV/gem5.build/config` 中检查
`PROTOCOL="..."`。

## 3. 两步实验的推荐运行顺序

### 第一步：大核/小核 IPC 对比

```bash
cd "$EXP6_ROOT"
python3 homework-test6/run_experiments.py \
    --gem5 "$GEM5_ROOT/build/RISCV/gem5.opt" \
    --suite single
```

该命令运行 `2 种核心 × 3 种负载 = 6` 组实验：

```text
matmul, bfs, bubble × big, little
```

默认只运行 MESI 两层缓存，避免把 MESI Two-Level 和 MESI Three-Level 的构建产物混用。若已经准备好三层协议构建，再加入：

```bash
--gem5-three-level /root/cssys/gem5-mesi-three/build/RISCV/gem5.opt
```

对应输出：

```text
results/single/mesi2-big-matmul/stats.txt
results/single/mesi2-little-matmul/stats.txt
...
```

主要统计量：

```text
board.processor.cores.core.ipc
board.processor.cores.core.cpi
board.processor.cores.core.numCycles
simTicks
```

### 第二步：异构双核调度

默认策略把矩阵乘和 BFS 放到大核，把冒泡排序放到小核。运行：

```bash
python3 homework-test6/run_experiments.py \
    --gem5 "$GEM5_ROOT/build/RISCV/gem5.opt" \
    --suite scheduler
```

该命令对三组任务各运行 `policy` 与 `swapped` 两个映射：

```text
(matmul, bfs)
(matmul, bubble)
(bfs, bubble)
```

`policy` 是按任务类型选择的策略，`swapped` 是交换大小核映射的对照组。
用两组的 `simTicks` 计算完成时间改善率：

```text
improvement = (swapped_ticks - policy_ticks) / swapped_ticks
```

结果写入：

```text
results/scheduler/
```

### 第三步：缓存替换策略和预取

```bash
python3 run_experiments.py \
    --gem5 "$GEM5_ROOT/build/RISCV/gem5.opt" \
    --suite cache
```

该配置使用经典缓存，建立：

```text
私有 L1I、L1D -> 私有 L2 -> 共享 L3 -> 主存
```

实验矩阵为 `LRU/LFU × 无预取/StridePrefetcher`。修改具体配置时，只需要
替换 `homework-test6/run_cache_study.py` 中的下列参数：

```python
system.l1d = make_cache(
    args.l1_size,
    8,
    args.replacement,
    args.prefetch == "stride",
)
```

缓存命中率和延迟使用以下统计量：

```text
system.l1d.overallMissRate::total
system.l1d.overallMissLatency::total
system.l2.overallMissRate::total
system.l3.overallMissRate::total
```

### 第四步：构建和运行矩阵乘加速器

先在 gem5 源码的副本上安装 overlay，不要直接修改原始 `gem5`：

```bash
cp -a "$GEM5_ROOT" /root/cssys/gem5-accel
chmod +x "$EXP6_ROOT/../accelerator_overlay/install_overlay.sh"
"$EXP6_ROOT/../accelerator_overlay/install_overlay.sh" \
    /root/cssys/gem5-accel
```

安装脚本实际执行两项修改：

1. 把 `accelerator_overlay/src/dev/matrix_accelerator` 复制到
   `gem5-accel/src/dev/matrix_accelerator`。
2. 在 `gem5-accel/src/dev/SConscript` 末尾追加：

```python
SConscript("matrix_accelerator/SConscript")
```

重新编译：

```bash
cd /root/cssys/gem5-accel
scons build/RISCV/gem5.opt -j"$(nproc)"
```

编译矩阵乘工作负载：

```bash
cd /root/cssys/gem5-accel/util/m5
scons riscv.CROSS_COMPILE=riscv64-linux-gnu- \
    build/riscv/out/libm5.a

cd "$EXP6_ROOT/workloads"
make GEM5_ROOT=/root/cssys/gem5-accel \
    CROSS_COMPILE=riscv64-linux-gnu-
```

如果环境中只有 `riscv64-unknown-elf-gcc`，把 `CROSS_COMPILE` 改成
`riscv64-unknown-elf-`。生成的工作负载是：

```text
matmul_accelerator
matmul_cpu
```

运行加速器版本：

```bash
GEM5=/root/cssys/gem5-accel/build/RISCV/gem5.opt \
"$EXP6_ROOT/run_accelerator.sh"
```

或者手动运行：

```bash
/root/cssys/gem5-accel/build/RISCV/gem5.opt \
  --outdir="$EXP6_ROOT/results/accelerator/accelerator" \
  "$EXP6_ROOT/run_accelerator.py" \
  --mode accelerator --cpu timing --matrix-size 64

/root/cssys/gem5-accel/build/RISCV/gem5.opt \
  --outdir="$EXP6_ROOT/results/accelerator/o3-cpu" \
  "$EXP6_ROOT/run_accelerator.py" \
  --mode cpu --cpu o3 --matrix-size 64
```

两个工作负载使用相同的矩阵地址和矩阵大小：

```text
A = 0x08000000
B = 0x0C000000
C = 0x10000000
control/status = 0x40000000
```

加速器统计量：

```text
system.accelerator.matrix_accelerator.commands
system.accelerator.matrix_accelerator.completed
system.accelerator.matrix_accelerator.dmaReadBytes
system.accelerator.matrix_accelerator.dmaWriteBytes
```

加速比：

```text
accelerator_speedup = o3_cpu_ticks / accelerator_ticks
```

## 4. 汇总和作图

所有实验串行运行会耗时较长，建议按上面的四个 suite 分批运行。运行结束后：

```bash
cd "$EXP6_ROOT"
python3 homework-test6/collect_stats.py
python3 -m pip install matplotlib
python3 homework-test6/plot_results.py
```

会生成：

```text
results/summary.csv
results/figures/single-core-ipc.png
results/figures/scheduler-time.png
results/figures/cache-study.png
results/figures/accelerator-speedup.png
```

## 5. MESI 三层缓存构建

当前 `build/RISCV/gem5.opt` 如果不是三层缓存协议，运行
`--cache-level 3` 会报协议不匹配。把 gem5 源码另复制一份后构建：

```bash
cp -a "$GEM5_ROOT" /root/cssys/gem5-mesi-three
cd /root/cssys/gem5-mesi-three
scons build/RISCV/gem5.opt -j"$(nproc)" PROTOCOL=MESI_Three_Level
```

然后使用该可执行文件重新运行 suite。不要把不同协议的构建产物混用。

若还要比较 MOESI，可另建构建目录：

```bash
cp -a "$GEM5_ROOT" /root/cssys/gem5-moesi
cd /root/cssys/gem5-moesi
scons build/RISCV/gem5.opt -j"$(nproc)" PROTOCOL=MOESI_AMD_Base
```

MOESI 没有与本工程同类的标准库异构缓存包装。协议实验使用固定 CPU、
缓存容量和矩阵乘负载，通过 gem5 官方 `se.py` 驱动：

```bash
GEM5_SOURCE=/root/cssys/gem5 \
GEM5_MESI=/root/cssys/gem5/build/RISCV/gem5.opt \
GEM5_MOESI=/root/cssys/gem5-moesi/build/RISCV/gem5.opt \
"$EXP6_ROOT/../run_protocol_compare.sh"
```

脚本会分别生成 `results/protocol/mesi` 和 `results/protocol/moesi`。
不要把 MESI 三层与 MOESI 的结果直接归因于协议一个因素；应同时固定缓存
容量、CPU 类型和负载。

## 6. 报告中的判断原则

- IPC 必须从 `stats.txt` 的实际字段读取，不要手写推测值。
- 调度效果必须与 `swapped` 对照组比较，不能只报告绝对时间。
- 缓存实验要同时报告 miss rate、miss latency 和总周期；命中率提高但
  预取流量增加时，周期数可能反而变差。
- 加速器实验要区分 DMA 传输时间、计算时间和回写时间。加速器使用固定
  `compute_latency` 建模，不代表真实芯片的电路级延迟。
- McPAT 不是 gem5 内置的实时统计插件。若没有安装 McPAT，应明确说明
  能耗数据未完成，不能伪造能耗结论。

