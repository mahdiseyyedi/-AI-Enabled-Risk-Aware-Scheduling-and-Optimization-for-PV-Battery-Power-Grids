# Task dictionary

| ID | Activity | Description | Scenario |
|---|---|---|---|
| A | Grid baseline assessment | Asset inspection, network review, and data collection | Both |
| B | PV forecasting integration | PV generation forecasting and data integration | Both |
| C | Battery forecasting integration | Storage-availability and battery-state modeling | Both |
| D | Traditional dispatch configuration | Rule-based dispatch logic | No AI only |
| E | AI-based dispatch and EMS | AI forecasting and optimized energy-management logic | AI only |
| F | Maintenance planning | Preventive planning without AI; predictive planning with AI | Both |
| G | Maintenance execution | Patching, repairs, upgrades, and physical interventions | Both |
| H | System-wide testing and validation | Reliability, safety, and performance testing | Both |
| I | Operational deployment | Go-live and handover | Both |

## Project architectures

### No AI

```mermaid
graph LR
A --> B
A --> C
B --> D
C --> D
B --> F
F --> G
D --> H
G --> H
H --> I
```

### With AI

```mermaid
graph LR
A --> B
A --> C
B --> E
C --> E
E --> F
F --> G
E --> H
H --> I
```

In the AI architecture, system testing may proceed after EMS readiness while maintenance execution continues in parallel. The project makespan is the latest finish among all active terminal branches.
