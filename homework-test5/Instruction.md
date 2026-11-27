# 实验五运行说明

## 1. 配置

- ISA：RISC-V
- 主板：`HW3RISCVBoard`
- 缓存：`HW3MESICache`
- 内存：`HW3DDR4`
- 时钟：`2GHz`
- 核心：`HW3BigCore`、`HW3LittleCore`、`HW3MediumCore0` 至 `HW3MediumCore3`

## 2. 单次运行

`build/RISCV/gem5.opt` 是 Linux x86-64 可执行文件，模拟必须在 WSL、Linux 容器或 Linux 服务器中运行。Windows PowerShell 只用于整理文件和传输目录。

进入 Linux 中的实验目录：

```bash
cd /path/to/5-实验五/gem5-assignment-zyz
chmod +x build/RISCV/gem5.opt build/RISCV/gem5py
./build/RISCV/gem5.opt --outdir=m5out/big-daxpy run.py --core big --workload daxpy
```

其中：

- `--core` 可选 `little`、`big`、`medium0`、`medium1`、`medium2`、`medium3`
- `--workload` 可选 `daxpy`、`bfs`、`bubble`

## 3. 批量运行

```bash
python3 run_experiments.py
```

首次运行 18 组实验时，建议按核心分两批执行，以控制时间和内存：

```bash
python3 run_experiments.py --cores little medium0 medium1 medium2 --overwrite
python3 run_experiments.py --cores big medium3 --overwrite
```

## 4. 汇总数据

```bash
python3 collect_stats.py
```

结果写入 `results/summary.csv` 和 `results/summary.md`。

## 5. 绘制帕累托前沿

安装绘图库：

```bash
python3 -m pip install matplotlib
```

默认使用 BFS 的性能数据绘制“横轴性能、纵轴面积”的散点图：

```bash
python3 plot_pareto.py --workload bfs
```

图片写入 `results/pareto.png`。也可以把 `bfs` 改为 `daxpy` 或 `bubble`，比较不同代表负载下的折中关系。
