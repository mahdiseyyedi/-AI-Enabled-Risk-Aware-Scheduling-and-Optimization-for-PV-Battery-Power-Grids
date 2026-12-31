import numpy as np
from ai_grid_schedule.metrics import build_result_tables, late_stage_index
from ai_grid_schedule.simulation import run_scenarios


def test_simulation_is_reproducible():
    a0, a1 = run_scenarios(reps=100, seed=7)
    b0, b1 = run_scenarios(reps=100, seed=7)
    assert np.array_equal(a0.durations, b0.durations)
    assert np.array_equal(a1.durations, b1.durations)


def test_ai_reduces_median_in_default_model():
    no_ai, ai = run_scenarios(reps=1000, seed=42)
    assert np.median(ai.durations) < np.median(no_ai.durations)
    schedule, emissions, critical, late, _, _ = build_result_tables(no_ai, ai)
    assert len(schedule) == 2
    assert late_stage_index(no_ai) >= late_stage_index(ai)
