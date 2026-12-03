"""Paths and task metadata shared by the experiment-six run scripts."""

from dataclasses import dataclass
from pathlib import Path

from gem5.resources.resource import BinaryResource


PROJECT_ROOT = Path(__file__).resolve().parent
WORKLOAD_ROOT = PROJECT_ROOT / "workloads"


@dataclass(frozen=True)
class TaskSpec:
    name: str
    binary: Path
    arguments: tuple[str, ...]
    task_class: str


def get_task(name, matrix_size=64):
    tasks = {
        "matmul": TaskSpec(
            name="matmul",
            binary=WORKLOAD_ROOT / "matmul" / "mm-ijk-gem5",
            arguments=(str(matrix_size),),
            task_class="compute_intensive",
        ),
        "bfs": TaskSpec(
            name="bfs",
            binary=WORKLOAD_ROOT / "bfs" / "bfs",
            arguments=(),
            task_class="memory_intensive",
        ),
        "bubble": TaskSpec(
            name="bubble",
            binary=WORKLOAD_ROOT / "bubble" / "bubble",
            arguments=(),
            task_class="branch_intensive",
        ),
    }
    try:
        spec = tasks[name]
    except KeyError as exc:
        raise ValueError(
            f"Unknown workload {name!r}; choose from {sorted(tasks)}"
        ) from exc
    if not spec.binary.exists():
        raise FileNotFoundError(
            f"Workload binary does not exist: {spec.binary}"
        )
    return spec


def as_binary_resource(spec):
    return BinaryResource(local_path=str(spec.binary))


def scheduled_workloads(first_name, second_name):
    """Cross-layer policy used by the heterogeneous scheduler experiment.

    Matrix multiplication benefits from the O3 core's width and ROB.  BFS is
    pointer-chasing heavy and also benefits from the larger O3 structures in
    this configuration.  Bubble sort is branch/dependency heavy and is placed
    on the in-order little core when paired with either of the other tasks.
    """

    if first_name == second_name:
        return first_name, second_name

    if "matmul" in (first_name, second_name):
        big_task = "matmul"
    elif "bfs" in (first_name, second_name):
        big_task = "bfs"
    else:
        big_task = first_name

    little_task = second_name if first_name == big_task else first_name
    return big_task, little_task

