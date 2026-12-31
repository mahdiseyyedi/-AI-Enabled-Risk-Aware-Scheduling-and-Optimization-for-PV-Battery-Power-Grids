from ai_grid_schedule.config import (
    AI_PREDECESSORS,
    NO_AI_PREDECESSORS,
    MEAN_DURATIONS_AI,
    MEAN_DURATIONS_NO_AI,
)
from ai_grid_schedule.cpm import assign_durations, compute_cpm, critical_tasks, init_nodes, project_duration


def test_no_ai_mean_case():
    nodes = init_nodes(NO_AI_PREDECESSORS)
    assign_durations(nodes, MEAN_DURATIONS_NO_AI)
    compute_cpm(nodes)
    assert project_duration(nodes) == 37
    assert set(["A", "B", "F", "G", "H", "I"]).issubset(critical_tasks(nodes))


def test_ai_mean_case_multiple_terminals():
    nodes = init_nodes(AI_PREDECESSORS)
    assign_durations(nodes, MEAN_DURATIONS_AI)
    compute_cpm(nodes)
    assert project_duration(nodes) == 29
    assert nodes["G"]["CP"] is True
    assert nodes["I"]["float"] > 0
