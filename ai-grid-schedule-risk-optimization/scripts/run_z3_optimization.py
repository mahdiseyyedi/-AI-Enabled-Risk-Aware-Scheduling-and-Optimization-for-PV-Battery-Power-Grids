#!/usr/bin/env python3
"""Run Z3 schedule optimization and export feasible/Pareto solutions."""

from pathlib import Path
import sys
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ai_grid_schedule.z3_optimizer import pareto_sweep, solve_schedule


def main():
    results = ROOT / "results"
    figures = results / "figures"
    results.mkdir(exist_ok=True)
    figures.mkdir(exist_ok=True)

    budgets = range(215, 371, 5)
    no_ai = pareto_sweep(ai=False, budgets=budgets)
    ai = pareto_sweep(ai=True, budgets=budgets)
    no_ai.to_csv(results / "pareto_solutions_no_ai.csv", index=False)
    ai.to_csv(results / "pareto_solutions_ai.csv", index=False)

    fig, ax = plt.subplots(figsize=(9, 6))
    if not no_ai.empty:
        ax.plot(no_ai["Total Cost"], no_ai["Makespan"], marker="o", label="No AI")
    if not ai.empty:
        ax.plot(ai["Total Cost"], ai["Makespan"], marker="o", label="With AI")
    ax.set(title="Z3 Pareto-Efficient Schedules", xlabel="Total cost (relative units)", ylabel="Makespan (days)")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.savefig(figures / "pareto_duration_cost.png", dpi=180, bbox_inches="tight")

    fig2, ax2 = plt.subplots(figsize=(9, 6))
    if not no_ai.empty:
        ax2.scatter(no_ai["Makespan"], no_ai["Emissions"], label="No AI")
    if not ai.empty:
        ax2.scatter(ai["Makespan"], ai["Emissions"], label="With AI")
    ax2.set(title="Duration and Delay-Derived Emissions", xlabel="Makespan (days)", ylabel="Emissions (tCO2)")
    ax2.grid(alpha=0.3)
    ax2.legend()
    fig2.savefig(figures / "duration_emissions_tradeoff.png", dpi=180, bbox_inches="tight")

    for scenario, flag, budget in [("No AI", False, 300), ("With AI", True, 300)]:
        solution = solve_schedule(ai=flag, budget_cap=budget)
        if solution:
            solution.schedule.to_csv(results / f"z3_schedule_{'ai' if flag else 'no_ai'}.csv", index=False)
            print(f"{scenario}: makespan={solution.makespan}, cost={solution.total_cost}, emissions={solution.emissions}")

    print("Z3 optimization outputs written to", results)


if __name__ == "__main__":
    main()
