# Assumptions and limitations

1. **Synthetic duration models.** The distributions are illustrative and must be calibrated with real project data before operational use.
2. **Independence.** Most task-duration samples are independent. Shared weather, supplier, or organizational risk factors are not modeled.
3. **AI effect.** AI changes selected distributions and dependency logic according to stated assumptions; the model does not prove causal impact in a real grid.
4. **Emissions proxy.** The 15 tCO2/day factor is a scenario parameter, not a measured carbon intensity. It represents prolonged fossil backup, curtailment, and inefficiency caused by delay.
5. **Criticality index.** The late-stage index is an expected count of critical late tasks per simulation, so multiplying it by 100 can exceed 100; it is not a probability.
6. **Resource abstraction.** Z3 resource conflicts and relative costs are simplified examples. Real planning needs crew calendars, skills, outage windows, contractual terms, and unit-consistent costs.
7. **Pareto interpretation.** With emissions derived only from delay, duration and emissions are aligned rather than conflicting. Cost creates the meaningful trade-off.
8. **No power-flow or dispatch simulation.** This repository evaluates project delivery and scheduling risk, not AC optimal power flow or real-time EMS performance.
