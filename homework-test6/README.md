# Experiment six code

Run from the project root (`gem5-assignment-zyz`):

```bash
python3 homework-test6/run_experiments.py \
  --gem5 /path/to/gem5/build/RISCV/gem5.opt \
  --suite single
```

Available suites:

```text
single
scheduler
cache
accelerator
all
```

The accelerator requires the source overlay in
`../../accelerator_overlay`.  See the top-level `Instruction.md` for the full
installation and build sequence.

