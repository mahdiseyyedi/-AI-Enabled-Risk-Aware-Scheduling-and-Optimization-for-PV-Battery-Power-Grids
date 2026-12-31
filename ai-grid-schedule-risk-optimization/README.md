# AI-Enabled Risk-Aware Scheduling and Optimization for PV–Battery Integrated Power Grids

A reproducible project-management and systems-engineering framework combining:

- **Critical Path Method (CPM)** for deterministic schedule structure;
- **Monte Carlo Probabilistic Risk Assessment (PRA)** for uncertain task durations and critical-path switching;
- **delay-derived CO₂ analysis** as an illustrative sustainability proxy;
- **Z3/SMT optimization** for precedence, no-overlap, crew, budget, deadline, and acceleration decisions;
- **PERT/CPM, Gantt, distribution, CDF, criticality, and Pareto visualizations**.

The project compares a traditional grid-modernization workflow with an AI-enabled architecture for a power grid integrating photovoltaic generation and battery storage.

## Research question

> How can AI-based forecasting, optimized dispatch, and predictive maintenance reduce schedule uncertainty, late-stage criticality, and delay-induced emissions in PV–battery grid projects, and how can Z3 identify feasible schedules under hard resource and budget constraints?

## Project contribution

The framework goes beyond a single deterministic deadline. It quantifies:

- project completion distributions and P50/P90/P95 dates;
- schedule variance and right-tail risk;
- task-level critical-path frequency;
- late-stage bottleneck concentration;
- illustrative CO₂ caused by delayed deployment;
- feasible and Pareto-efficient Z3 schedules under budget and crew limits.

## Project tasks

| ID | Activity | Description |
|---|---|---|
| A | Grid baseline assessment | Asset inspection, network review, and data collection |
| B | PV forecasting integration | PV generation forecasting and data integration |
| C | Battery forecasting integration | Storage availability and battery-state modeling |
| D | Traditional dispatch configuration | Rule-based dispatch used only without AI |
| E | AI-based dispatch and EMS | AI forecasting and optimized energy management |
| F | Maintenance planning | Preventive planning without AI; predictive planning with AI |
| G | Maintenance execution | Patching, repairs, upgrades, and physical interventions |
| H | System-wide testing and validation | Reliability, safety, and performance tests |
| I | Operational deployment | Go-live and handover |

## Scenario architectures

### Traditional / no-AI

```mermaid
graph LR
A[A: Grid assessment] --> B[B: PV forecasting]
A --> C[C: Battery forecasting]
B --> D[D: Traditional dispatch]
C --> D
B --> F[F: Preventive maintenance planning]
F --> G[G: Maintenance execution]
D --> H[H: System testing]
G --> H
H --> I[I: Go-live]
```

### AI-enabled

```mermaid
graph LR
A[A: Grid assessment] --> B[B: PV forecasting]
A --> C[C: Battery forecasting]
B --> E[E: AI EMS and dispatch]
C --> E
E --> F[F: Predictive maintenance planning]
F --> G[G: Maintenance execution]
E --> H[H: System testing]
H --> I[I: Go-live]
```

In the AI scenario, validation may proceed after EMS readiness while maintenance execution continues in parallel. The project finishes when all active terminal branches are complete.

## Method

### 1. Deterministic CPM

The code performs a forward pass and backward pass to compute ES, EF, LS, LF, float, critical tasks, and critical edges. Mean-case PERT/CPM and Gantt charts expose structural bottlenecks.

### 2. Monte Carlo PRA

For every replication, task durations are sampled from documented fixed, normal, discrete, uniform-driven, availability-driven, or lognormal models. CPM is recomputed and the project duration and critical tasks are recorded.

### 3. Delay-derived emissions

The repository uses the transparent proxy

```text
emissions = max(project duration - AI P50 baseline, 0) × emission factor
```

The default `15 tCO₂/day` value is illustrative and should be replaced with a validated project-specific factor before real-world use.

### 4. Z3/SMT optimization

The optimizer uses deterministic mean durations and can:

- enforce task precedence;
- prevent overlap when scarce crews are shared;
- purchase an additional crew at a cost;
- accelerate selected tasks within a budget;
- enforce a deadline;
- minimize makespan, cost, and delay-derived emissions;
- generate non-dominated budget–duration–emissions solutions.

Because the emissions proxy is monotonic in schedule delay, the principal non-trivial Pareto trade-off is **duration versus cost**, with emissions reported as a consequence of duration.


## Reproducible example results

Using 5,000 replications and seed 42, the included synthetic model produced:

| Scenario | Mean | P50 | P90 | P95 | Std. dev. |
|---|---:|---:|---:|---:|---:|
| No AI | 35.51 | 35 | 41 | 43 | 4.46 |
| With AI | 29.17 | 29 | 32 | 33 | 2.47 |

The illustrative delay-emissions proxy produced mean values of 98.86 tCO₂ without AI and 15.91 tCO₂ with AI. These values are **model outputs, not empirical claims**.

![Project duration distributions](results/figures/duration_distribution.png)

![Critical path frequency](results/figures/critical_path_frequency.png)

## Repository structure

```text
.
├── README.md
├── LICENSE
├── CITATION.cff
├── pyproject.toml
├── requirements.txt
├── data/
│   └── README.md
├── docs/
│   ├── methodology.md
│   ├── task_dictionary.md
│   ├── assumptions_and_limitations.md
│   └── github_upload_guide.md
├── notebooks/
│   ├── 01_cpm_pra_analysis.ipynb
│   └── 02_z3_schedule_optimization.ipynb
├── results/
│   ├── figures/
│   └── generated CSV tables
├── scripts/
│   ├── run_cpm_pra.py
│   └── run_z3_optimization.py
├── src/ai_grid_schedule/
│   ├── config.py
│   ├── cpm.py
│   ├── distributions.py
│   ├── metrics.py
│   ├── simulation.py
│   ├── visualization.py
│   └── z3_optimizer.py
└── tests/
```

## Installation

```bash
git clone https://github.com/YOUR_USERNAME/ai-grid-schedule-risk-optimization.git
cd ai-grid-schedule-risk-optimization
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e .
pip install -r requirements-dev.txt
```

## Run the CPM + PRA analysis

```bash
python scripts/run_cpm_pra.py --reps 5000 --seed 42
```

Generated outputs include:

- `results/schedule_summary.csv`
- `results/emissions_summary.csv`
- `results/critical_path_frequency.csv`
- `results/late_stage_index.csv`
- mean-case activity tables;
- duration histogram and CDF;
- critical-path frequency chart;
- emissions distribution;
- PERT/CPM and Gantt charts;
- interactive Plotly PERT charts in HTML.

## Run the Z3 optimization

```bash
python scripts/run_z3_optimization.py
```

This generates feasible optimized schedules, Pareto-efficient solution tables, and cost–duration/emissions plots.

## Run notebooks

```bash
jupyter lab
```

Open the notebooks in numerical order. They import reusable functions from `src/` instead of duplicating the entire implementation.

## Run tests

```bash
pytest -q
```

## Reproducibility

The default Monte Carlo run uses 5,000 replications and a fixed random seed. Shared tasks use the same documented duration models, while the two scenario runs use independent reproducible random streams.

## Important limitations

- The probability distributions and cost coefficients are synthetic and illustrative.
- The model evaluates project schedule risk, not AC power flow, real-time dispatch performance, or physical battery degradation.
- The emissions calculation is a delay penalty proxy, not a measured lifecycle assessment.
- AI benefits are scenario assumptions that require empirical validation with real utility data.
- The resource model is simplified and should be extended with real crew calendars, skills, outage windows, and contracts.

See [`docs/assumptions_and_limitations.md`](docs/assumptions_and_limitations.md) for the full list.

## CV-ready project summary

> Developed a hybrid CPM, Monte Carlo PRA, and Z3/SMT optimization framework for PV–battery grid projects to quantify P50/P90/P95 schedule risk, critical-path dynamics, late-stage bottlenecks, and delay-induced CO₂ emissions under AI-enabled versus traditional dispatch and maintenance strategies. Enforced precedence, no-overlap, crew, budget, and deadline constraints and explored Pareto-efficient duration–cost–emissions schedules.

## License

Released under the MIT License. Replace the license before publication if a different licensing policy is required.

## Author

**Seyed Mahdi Seyedishandiz**
