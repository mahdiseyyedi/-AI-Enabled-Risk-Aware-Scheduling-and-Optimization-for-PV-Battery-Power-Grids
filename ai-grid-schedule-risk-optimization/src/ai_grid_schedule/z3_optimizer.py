"""Z3/SMT schedule optimization with precedence, resource, and budget constraints."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Mapping, Optional, Sequence, Tuple
import pandas as pd
from z3 import And, Bool, If, Implies, Int, Not, Optimize, Or, Sum, sat

from .config import (
    AI_PREDECESSORS,
    NO_AI_PREDECESSORS,
    MEAN_DURATIONS_AI,
    MEAN_DURATIONS_NO_AI,
)

BASE_COST = {
    "A": 20,
    "B": 35,
    "C": 30,
    "D": 25,
    "E": 45,
    "F": 20,
    "G": 50,
    "H": 25,
    "I": 10,
}

# task -> (days saved, extra cost)
ACCELERATION = {
    "A": (0, 0),
    "B": (2, 20),
    "C": (1, 15),
    "D": (2, 20),
    "E": (2, 25),
    "F": (2, 20),
    "G": (3, 30),
    "H": (1, 10),
    "I": (0, 0),
}

EXTRA_CREW_COST = 30
DEFAULT_EMISSION_BASELINE = 29
DEFAULT_EMISSION_FACTOR = 15

# Pairs that require the same scarce multidisciplinary resource unless an
# additional crew is purchased. These are deliberately scenario-dependent.
NO_AI_CONFLICTS = [("B", "C"), ("D", "F")]
AI_CONFLICTS = [("B", "C"), ("G", "H")]


@dataclass(frozen=True)
class OptimizationSolution:
    scenario: str
    makespan: int
    total_cost: int
    emissions: int
    extra_crew: bool
    accelerated_tasks: Tuple[str, ...]
    schedule: pd.DataFrame


def _active_config(ai: bool):
    if ai:
        return AI_PREDECESSORS, MEAN_DURATIONS_AI, AI_CONFLICTS
    return NO_AI_PREDECESSORS, MEAN_DURATIONS_NO_AI, NO_AI_CONFLICTS


def solve_schedule(
    ai: bool,
    budget_cap: int,
    deadline: Optional[int] = None,
    emission_baseline: int = DEFAULT_EMISSION_BASELINE,
    emission_factor: int = DEFAULT_EMISSION_FACTOR,
) -> Optional[OptimizationSolution]:
    """Find a minimum-makespan feasible schedule under a budget cap.

    The model includes:
    * precedence constraints;
    * non-negative integer start times;
    * conditional no-overlap constraints for scarce crews;
    * optional task acceleration under budget;
    * an optional extra crew that relaxes the listed resource conflicts;
    * delay-derived emissions.
    """
    predecessors, base_durations, conflicts = _active_config(ai)
    tasks = list(predecessors)
    opt = Optimize()

    start = {task: Int(f"start_{task}") for task in tasks}
    accelerated = {task: Bool(f"accelerated_{task}") for task in tasks}
    extra_crew = Bool("extra_crew")

    duration = {}
    end = {}
    for task in tasks:
        saved, _ = ACCELERATION[task]
        duration[task] = Int(f"duration_{task}")
        opt.add(duration[task] == base_durations[task] - If(accelerated[task], saved, 0))
        opt.add(duration[task] >= 1)
        if saved == 0:
            opt.add(Not(accelerated[task]))
        opt.add(start[task] >= 0)
        end[task] = start[task] + duration[task]

    for task, preds in predecessors.items():
        for pred in preds:
            opt.add(start[task] >= end[pred])

    # If no additional crew is purchased, conflicting tasks cannot overlap.
    for first, second in conflicts:
        opt.add(
            Implies(
                Not(extra_crew),
                Or(start[first] >= end[second], start[second] >= end[first]),
            )
        )

    total_cost = Int("total_cost")
    base_total = sum(BASE_COST[t] for t in tasks)
    accel_terms = [If(accelerated[t], ACCELERATION[t][1], 0) for t in tasks]
    opt.add(total_cost == base_total + Sum(accel_terms) + If(extra_crew, EXTRA_CREW_COST, 0))
    opt.add(total_cost <= budget_cap)

    makespan = Int("makespan")
    for task in tasks:
        opt.add(makespan >= end[task])
    opt.add(makespan >= 0)
    if deadline is not None:
        opt.add(makespan <= deadline)

    emissions = Int("emissions")
    opt.add(emissions == If(makespan > emission_baseline, (makespan - emission_baseline) * emission_factor, 0))

    # Lexicographic optimization: fastest schedule, then least cost, then emissions.
    opt.minimize(makespan)
    opt.minimize(total_cost)
    opt.minimize(emissions)

    if opt.check() != sat:
        return None

    model = opt.model()
    rows = []
    chosen = []
    for task in tasks:
        # BoolRef -> string conversion is reliable across z3py versions.
        is_accelerated = str(model.eval(accelerated[task], model_completion=True)) == "True"
        if is_accelerated:
            chosen.append(task)
        rows.append(
            {
                "Task": task,
                "Start": model.eval(start[task]).as_long(),
                "Duration": model.eval(duration[task]).as_long(),
                "End": model.eval(end[task]).as_long(),
                "Accelerated": is_accelerated,
            }
        )

    return OptimizationSolution(
        scenario="With AI" if ai else "No AI",
        makespan=model.eval(makespan).as_long(),
        total_cost=model.eval(total_cost).as_long(),
        emissions=model.eval(emissions).as_long(),
        extra_crew=str(model.eval(extra_crew, model_completion=True)) == "True",
        accelerated_tasks=tuple(chosen),
        schedule=pd.DataFrame(rows).sort_values(["Start", "Task"]).reset_index(drop=True),
    )


def pareto_sweep(ai: bool, budgets: Iterable[int]) -> pd.DataFrame:
    rows = []
    for budget in budgets:
        solution = solve_schedule(ai=ai, budget_cap=int(budget))
        if solution is None:
            continue
        rows.append(
            {
                "Scenario": solution.scenario,
                "Budget Cap": int(budget),
                "Makespan": solution.makespan,
                "Total Cost": solution.total_cost,
                "Emissions": solution.emissions,
                "Extra Crew": solution.extra_crew,
                "Accelerated Tasks": ",".join(solution.accelerated_tasks),
            }
        )
    frame = pd.DataFrame(rows).drop_duplicates(subset=["Scenario", "Makespan", "Total Cost", "Emissions"])
    if frame.empty:
        return frame

    # Keep non-dominated solutions for (makespan, total cost, emissions).
    keep = []
    values = frame[["Makespan", "Total Cost", "Emissions"]].to_numpy()
    for i, candidate in enumerate(values):
        dominated = False
        for j, other in enumerate(values):
            if i == j:
                continue
            if (other <= candidate).all() and (other < candidate).any():
                dominated = True
                break
        keep.append(not dominated)
    return frame.loc[keep].sort_values(["Makespan", "Total Cost"]).reset_index(drop=True)
