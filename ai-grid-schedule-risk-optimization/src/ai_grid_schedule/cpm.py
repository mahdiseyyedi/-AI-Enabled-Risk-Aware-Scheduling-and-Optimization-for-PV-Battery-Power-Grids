"""Critical Path Method implementation supporting multiple terminal branches."""

from __future__ import annotations

from copy import deepcopy
from typing import Dict, Iterable, List, Mapping, MutableMapping, Tuple

Node = MutableMapping[str, object]
NodeMap = Dict[str, Node]


def init_nodes(predecessors: Mapping[str, Iterable[str]]) -> NodeMap:
    """Create a fresh activity-on-node network from predecessor definitions."""
    task_ids = list(predecessors.keys())
    nodes: NodeMap = {
        task: {
            "dur": 0,
            "ES": 0,
            "EF": 0,
            "LS": float("inf"),
            "LF": float("inf"),
            "float": 0,
            "CP": False,
            "pred": list(predecessors[task]),
            "succ": [],
        }
        for task in task_ids
    }

    for task, preds in predecessors.items():
        for pred in preds:
            if pred not in nodes:
                raise KeyError(f"Unknown predecessor {pred!r} for task {task!r}")
            nodes[pred]["succ"].append(task)
    return nodes


def assign_durations(nodes: NodeMap, durations: Mapping[str, int]) -> None:
    missing = set(nodes) - set(durations)
    extra = set(durations) - set(nodes)
    if missing:
        raise KeyError(f"Missing durations for tasks: {sorted(missing)}")
    if extra:
        raise KeyError(f"Durations supplied for inactive tasks: {sorted(extra)}")
    for task, duration in durations.items():
        if duration < 0:
            raise ValueError(f"Duration must be non-negative for {task}")
        nodes[task]["dur"] = int(duration)


def forward_pass(nodes: NodeMap) -> None:
    """Compute earliest start and finish times in topological order."""
    for data in nodes.values():
        data["ES"] = 0
        data["EF"] = 0

    done: set[str] = set()
    while len(done) < len(nodes):
        progress = False
        for task, data in nodes.items():
            if task in done:
                continue
            preds: List[str] = data["pred"]  # type: ignore[assignment]
            if all(pred in done for pred in preds):
                data["ES"] = max((nodes[p]["EF"] for p in preds), default=0)
                data["EF"] = int(data["ES"]) + int(data["dur"])
                done.add(task)
                progress = True
        if not progress:
            raise ValueError("Dependency graph contains a cycle or unresolved predecessor")


def backward_pass(nodes: NodeMap) -> None:
    """Compute latest start and finish times from the project finish backward."""
    project_finish = max(int(data["EF"]) for data in nodes.values())
    for data in nodes.values():
        data["LS"] = float("inf")
        data["LF"] = float("inf")

    done: set[str] = set()
    while len(done) < len(nodes):
        progress = False
        for task, data in nodes.items():
            if task in done:
                continue
            succs: List[str] = data["succ"]  # type: ignore[assignment]
            if all(succ in done for succ in succs):
                data["LF"] = min((nodes[s]["LS"] for s in succs), default=project_finish)
                data["LS"] = int(data["LF"]) - int(data["dur"])
                done.add(task)
                progress = True
        if not progress:
            raise ValueError("Dependency graph contains a cycle or unresolved successor")


def compute_cpm(nodes: NodeMap, tolerance: float = 1e-9) -> NodeMap:
    forward_pass(nodes)
    backward_pass(nodes)
    for data in nodes.values():
        data["float"] = int(data["LS"]) - int(data["ES"])
        data["CP"] = abs(float(data["float"])) <= tolerance
    return nodes


def project_duration(nodes: NodeMap) -> int:
    return max(int(data["EF"]) for data in nodes.values())


def critical_tasks(nodes: NodeMap) -> List[str]:
    return [task for task, data in nodes.items() if bool(data["CP"])]


def critical_edges(nodes: NodeMap) -> List[Tuple[str, str]]:
    """Return zero-slack edges connecting critical tasks."""
    edges: List[Tuple[str, str]] = []
    for task, data in nodes.items():
        if not bool(data["CP"]):
            continue
        for succ in data["succ"]:  # type: ignore[union-attr]
            if bool(nodes[succ]["CP"]) and int(data["EF"]) == int(nodes[succ]["ES"]):
                edges.append((task, succ))
    return edges


def activity_table(nodes: NodeMap):
    import pandas as pd

    rows = []
    for task, data in nodes.items():
        rows.append(
            {
                "Task": task,
                "Duration": int(data["dur"]),
                "ES": int(data["ES"]),
                "EF": int(data["EF"]),
                "LS": int(data["LS"]),
                "LF": int(data["LF"]),
                "Float": int(data["float"]),
                "Critical": bool(data["CP"]),
            }
        )
    return pd.DataFrame(rows).set_index("Task")
