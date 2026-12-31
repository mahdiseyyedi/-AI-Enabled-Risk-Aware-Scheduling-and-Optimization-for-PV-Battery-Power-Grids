"""Project configuration and documented modeling assumptions."""

from __future__ import annotations

TASK_NAMES = {
    "A": "Grid baseline assessment",
    "B": "PV forecasting integration",
    "C": "Battery forecasting integration",
    "D": "Traditional dispatch configuration",
    "E": "AI-based dispatch and EMS",
    "F": "Maintenance planning",
    "G": "Maintenance execution",
    "H": "System-wide testing and validation",
    "I": "Operational deployment",
}

TASK_DESCRIPTIONS = {
    "A": "Asset inspection, network review, and data collection.",
    "B": "PV generation forecasting setup and data integration.",
    "C": "Battery state and storage-availability modeling.",
    "D": "Rule-based dispatch logic used only in the no-AI scenario.",
    "E": "AI forecasting and optimized energy-management logic used only in the AI scenario.",
    "F": "Preventive planning without AI or predictive planning with AI.",
    "G": "Physical patching, repairs, upgrades, and maintenance execution.",
    "H": "Reliability, performance, safety, and commissioning tests.",
    "I": "Go-live and operational handover.",
}

# Predecessor representation: task -> immediate predecessors.
# No-AI: B and C are parallel; D and F form parallel branches; H waits for D and G.
NO_AI_PREDECESSORS = {
    "A": [],
    "B": ["A"],
    "C": ["A"],
    "D": ["B", "C"],
    "F": ["B"],
    "G": ["F"],
    "H": ["D", "G"],
    "I": ["H"],
}

# AI: B and C are parallel and feed the AI EMS. Testing may start when the
# EMS is ready, while predictive-maintenance execution continues in parallel.
# Project completion is the latest finish among all active terminal tasks.
AI_PREDECESSORS = {
    "A": [],
    "B": ["A"],
    "C": ["A"],
    "E": ["B", "C"],
    "F": ["E"],
    "G": ["F"],
    "H": ["E"],
    "I": ["H"],
}

MEAN_DURATIONS_NO_AI = {
    "A": 6,
    "B": 8,
    "C": 8,
    "D": 7,
    "F": 7,
    "G": 8,
    "H": 6,
    "I": 2,
}

MEAN_DURATIONS_AI = {
    "A": 6,
    "B": 7,
    "C": 7,
    "E": 5,
    "F": 5,
    "G": 6,
    "H": 5,
    "I": 2,
}

DEFAULT_REPLICATIONS = 5_000
DEFAULT_SEED = 42
DEFAULT_EMISSION_FACTOR = 15.0  # illustrative tonnes CO2 per delayed day
