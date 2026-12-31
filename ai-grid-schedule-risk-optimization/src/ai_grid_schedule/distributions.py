"""Task-duration sampling models for the Monte Carlo PRA."""

from __future__ import annotations

from typing import Dict
import numpy as np


def _positive_integer(value: float) -> int:
    """Round a sampled duration and enforce a minimum duration of one day."""
    return max(1, int(round(float(value))))


def sample_normal(rng: np.random.Generator, mean: float, std: float) -> int:
    return _positive_integer(rng.normal(mean, std))


def sample_task_durations(ai: bool, rng: np.random.Generator) -> Dict[str, int]:
    """Sample one internally consistent set of task durations.

    Notes
    -----
    * Task B uses a risk-driver model: component/data availability is sampled
      first, then mapped linearly to duration.
    * Task F uses a lognormal distribution because maintenance-planning delays
      are non-negative and can have a long right tail. NumPy's ``mean`` and
      ``sigma`` parameters are in log-space.
    """
    durations: Dict[str, int] = {}

    # A: deterministic baseline assessment.
    durations["A"] = 6

    # B: availability-driven linear speed-up, 50% -> 10 days, 80%+ -> 6 days.
    availability = max(50.0, float(rng.normal(60.0, 10.0)))
    if availability >= 80.0:
        durations["B"] = 6
    else:
        mapped = 10.0 - (10.0 - 6.0) / (80.0 - 50.0) * (availability - 50.0)
        durations["B"] = _positive_integer(mapped)

    # C: discrete battery-integration scenarios.
    durations["C"] = int(rng.choice([6, 7, 9], p=[0.3, 0.5, 0.2]))

    if ai:
        # E: AI EMS and dispatch integration.
        durations["E"] = sample_normal(rng, 5.0, 1.5)
        # F: predictive-maintenance planning; lower log-space dispersion.
        durations["F"] = _positive_integer(rng.lognormal(mean=1.2, sigma=0.2))
        # G: better fault localization and maintenance preparation.
        durations["G"] = sample_normal(rng, 6.0, 1.5)
    else:
        # D: staff-quality-driven traditional dispatch configuration.
        quality = float(rng.uniform(0.0, 1.0))
        durations["D"] = _positive_integer(8.0 - 3.0 * quality)
        # F: preventive/reactive planning with a heavier right tail.
        durations["F"] = _positive_integer(rng.lognormal(mean=1.6, sigma=0.5))
        durations["G"] = sample_normal(rng, 9.0, 3.0)

    # H: discrete validation outcomes; I: fixed go-live window.
    durations["H"] = int(rng.choice([3, 4, 6], p=[0.3, 0.4, 0.3]))
    durations["I"] = 2
    return durations
