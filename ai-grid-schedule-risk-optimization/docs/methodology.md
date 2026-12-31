# Methodology

## 1. Deterministic CPM

For each active project architecture, the code calculates:

- earliest start and finish through a forward pass;
- latest start and finish through a backward pass;
- total float;
- critical tasks and zero-slack edges;
- mean-case PERT/CPM and Gantt visualizations.

For parallel predecessors, the successor starts after the **latest** predecessor finish. For multiple successors, a predecessor's latest finish is the **earliest** successor latest start.

## 2. Monte Carlo probabilistic risk assessment

Each replication:

1. samples uncertain task durations;
2. constructs the scenario-specific dependency network;
3. recomputes CPM;
4. stores project duration and critical-task membership.

The outputs include mean, standard deviation, P50, P90, P95, task criticality frequency, and a late-stage criticality index.

## 3. Delay-derived emissions

The illustrative emissions proxy is

\[
E = \max(T - T_{\mathrm{AI},50}, 0) \times f_E,
\]

where `T` is project duration, `T_AI,50` is the AI scenario median, and `f_E` is an assumed emissions factor. This is a **schedule-delay proxy**, not a physical power-system emissions model.

## 4. Z3/SMT optimization

The Z3 extension uses deterministic mean durations and enforces:

- precedence constraints;
- non-negative integer start times;
- conditional no-overlap constraints for scarce crews;
- optional task acceleration;
- budget caps;
- optional deadlines;
- makespan and delay-derived emissions.

A budget sweep produces non-dominated cost-duration-emissions solutions. Because emissions are defined as a monotonic function of delay, the non-trivial decision trade-off is primarily **duration versus cost**; emissions decrease as makespan decreases.
