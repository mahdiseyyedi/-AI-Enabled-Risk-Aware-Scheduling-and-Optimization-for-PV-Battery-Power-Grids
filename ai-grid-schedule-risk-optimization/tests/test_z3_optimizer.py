from ai_grid_schedule.z3_optimizer import pareto_sweep, solve_schedule


def test_z3_finds_feasible_schedule():
    solution = solve_schedule(ai=True, budget_cap=300)
    assert solution is not None
    assert solution.makespan > 0
    assert solution.total_cost <= 300


def test_tight_budget_can_be_infeasible():
    assert solve_schedule(ai=True, budget_cap=100) is None


def test_pareto_sweep_returns_points():
    frame = pareto_sweep(ai=False, budgets=range(215, 321, 10))
    assert not frame.empty
