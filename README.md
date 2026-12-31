# Data

This project is **model-driven** and does not require an external dataset. Task durations are sampled from documented synthetic probability distributions in `src/ai_grid_schedule/distributions.py`.

To adapt the framework to a real utility project, replace the synthetic parameters with estimates derived from:

- work-breakdown-structure records;
- SCADA and maintenance logs;
- procurement lead-time data;
- commissioning and outage histories;
- validated emissions factors.

Do not commit confidential utility or personal data to a public repository.
