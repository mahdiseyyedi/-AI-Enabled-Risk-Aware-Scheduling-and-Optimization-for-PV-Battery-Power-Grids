"""Schedule-risk, emissions, and criticality metrics."""

from __future__ import annotations

from typing import Iterable, Sequence, Tuple
import numpy as np
import pandas as pd

from .simulation import SimulationResult


def schedule_summary(result: SimulationResult) -> dict:
    values = result.durations
    return {
        "Scenario": result.scenario,
        "Mean": float(np.mean(values)),
        "P50": float(np.percentile(values, 50)),
        "P90": float(np.percentile(values, 90)),
        "P95": float(np.percentile(values, 95)),
        "Std Dev": float(np.std(values)),
    }


def delay_emissions(durations: np.ndarray, baseline: float, factor: float = 15.0) -> np.ndarray:
    """Illustrative delay-induced emissions, not a physical grid-emissions model."""
    return np.maximum(durations.astype(float) - baseline, 0.0) * factor


def critical_frequency_table(no_ai: SimulationResult, ai: SimulationResult) -> pd.DataFrame:
    tasks = sorted(set(no_ai.critical_counts) | set(ai.critical_counts))
    rows = []
    for task in tasks:
        rows.append(
            {
                "Task": task,
                "No AI (%)": 100.0 * no_ai.critical_counts.get(task, 0) / no_ai.replications,
                "With AI (%)": 100.0 * ai.critical_counts.get(task, 0) / ai.replications,
            }
        )
    return pd.DataFrame(rows).set_index("Task")


def late_stage_index(result: SimulationResult, late_tasks: Sequence[str] = ("G", "H")) -> float:
    """Expected number of selected late-stage tasks that are critical per run.

    This value may exceed 1 because multiple late-stage tasks can be critical in
    the same simulation. Multiplying by 100 yields an index, not a probability.
    """
    return sum(result.critical_counts.get(task, 0) for task in late_tasks) / result.replications


def build_result_tables(
    no_ai: SimulationResult,
    ai: SimulationResult,
    emission_factor: float = 15.0,
):
    schedule = pd.DataFrame([schedule_summary(no_ai), schedule_summary(ai)])
    baseline = float(np.percentile(ai.durations, 50))
    emissions_no_ai = delay_emissions(no_ai.durations, baseline, emission_factor)
    emissions_ai = delay_emissions(ai.durations, baseline, emission_factor)
    emissions = pd.DataFrame(
        {
            "Scenario": ["No AI", "With AI"],
            "Baseline (days)": [baseline, baseline],
            "Mean Emissions (tCO2)": [float(np.mean(emissions_no_ai)), float(np.mean(emissions_ai))],
            "P95 Emissions (tCO2)": [
                float(np.percentile(emissions_no_ai, 95)),
                float(np.percentile(emissions_ai, 95)),
            ],
        }
    )
    critical = critical_frequency_table(no_ai, ai)

    no_ai_late = late_stage_index(no_ai)
    ai_late = late_stage_index(ai)
    late = pd.DataFrame(
        {
            "Scenario": ["No AI", "With AI"],
            "Expected Critical Late Tasks per Run": [no_ai_late, ai_late],
            "Index x100": [100.0 * no_ai_late, 100.0 * ai_late],
        }
    )
    return schedule, emissions, critical, late, emissions_no_ai, emissions_ai
