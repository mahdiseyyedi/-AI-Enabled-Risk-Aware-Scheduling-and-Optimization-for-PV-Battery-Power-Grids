"""Monte Carlo CPM simulation for AI and no-AI project architectures."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Mapping
import numpy as np

from .config import AI_PREDECESSORS, NO_AI_PREDECESSORS
from .cpm import assign_durations, compute_cpm, init_nodes, project_duration
from .distributions import sample_task_durations


@dataclass(frozen=True)
class SimulationResult:
    scenario: str
    durations: np.ndarray
    critical_counts: Dict[str, int]
    replications: int
    seed: int


def run_simulation(ai: bool, reps: int = 5_000, seed: int = 42) -> SimulationResult:
    if reps <= 0:
        raise ValueError("reps must be positive")

    predecessors = AI_PREDECESSORS if ai else NO_AI_PREDECESSORS
    rng = np.random.default_rng(seed)
    durations = np.empty(reps, dtype=int)
    critical_counts = {task: 0 for task in sorted(set(AI_PREDECESSORS) | set(NO_AI_PREDECESSORS))}

    for index in range(reps):
        nodes = init_nodes(predecessors)
        sampled = sample_task_durations(ai=ai, rng=rng)
        assign_durations(nodes, sampled)
        compute_cpm(nodes)
        durations[index] = project_duration(nodes)
        for task, data in nodes.items():
            if bool(data["CP"]):
                critical_counts[task] += 1

    return SimulationResult(
        scenario="With AI" if ai else "No AI",
        durations=durations,
        critical_counts=critical_counts,
        replications=reps,
        seed=seed,
    )


def run_scenarios(reps: int = 5_000, seed: int = 42):
    """Run both scenarios with reproducible but independent random streams."""
    no_ai = run_simulation(ai=False, reps=reps, seed=seed)
    ai = run_simulation(ai=True, reps=reps, seed=seed + 1)
    return no_ai, ai
