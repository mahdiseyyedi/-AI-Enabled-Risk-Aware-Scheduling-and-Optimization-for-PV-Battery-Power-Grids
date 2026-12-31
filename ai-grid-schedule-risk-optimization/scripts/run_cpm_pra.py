#!/usr/bin/env python3
"""Run the reproducible CPM + Monte Carlo PRA and export tables/figures."""

from pathlib import Path
import argparse
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import matplotlib.pyplot as plt

from ai_grid_schedule.config import (
    AI_PREDECESSORS,
    NO_AI_PREDECESSORS,
    MEAN_DURATIONS_AI,
    MEAN_DURATIONS_NO_AI,
)
from ai_grid_schedule.cpm import activity_table, assign_durations, compute_cpm, init_nodes
from ai_grid_schedule.metrics import build_result_tables
from ai_grid_schedule.simulation import run_scenarios
from ai_grid_schedule.visualization import (
    plot_cdf,
    plot_critical_frequencies,
    plot_duration_histogram,
    plot_emissions,
    plot_gantt,
    plot_pert,
    write_interactive_pert,
)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--reps", type=int, default=5000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    results = ROOT / "results"
    figures = results / "figures"
    results.mkdir(exist_ok=True)
    figures.mkdir(exist_ok=True)

    no_ai, ai = run_scenarios(reps=args.reps, seed=args.seed)
    schedule, emissions, critical, late, emissions_no_ai, emissions_ai = build_result_tables(no_ai, ai)
    schedule.to_csv(results / "schedule_summary.csv", index=False)
    emissions.to_csv(results / "emissions_summary.csv", index=False)
    critical.to_csv(results / "critical_path_frequency.csv")
    late.to_csv(results / "late_stage_index.csv", index=False)

    plot_duration_histogram(no_ai.durations, ai.durations, figures / "duration_distribution.png")
    plot_cdf(no_ai.durations, ai.durations, figures / "duration_cdf.png")
    plot_critical_frequencies(critical, figures / "critical_path_frequency.png")
    plot_emissions(emissions_no_ai, emissions_ai, figures / "delay_emissions.png")

    for label, preds, durations, stem in [
        ("No AI", NO_AI_PREDECESSORS, MEAN_DURATIONS_NO_AI, "no_ai"),
        ("With AI", AI_PREDECESSORS, MEAN_DURATIONS_AI, "ai"),
    ]:
        nodes = init_nodes(preds)
        assign_durations(nodes, durations)
        compute_cpm(nodes)
        activity_table(nodes).to_csv(results / f"mean_case_{stem}.csv")
        plot_pert(nodes, f"PERT/CPM Network — {label}", figures / f"pert_{stem}.png")
        plot_gantt(nodes, f"Mean-Case Gantt — {label}", figures / f"gantt_{stem}.png")
        write_interactive_pert(nodes, f"Interactive PERT/CPM — {label}", figures / f"pert_{stem}.html")

    plt.close("all")
    print(schedule.to_string(index=False))
    print("\nResults written to", results)


if __name__ == "__main__":
    main()
