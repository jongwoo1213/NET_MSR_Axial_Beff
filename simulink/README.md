# Simulink system example

Simplified 100 MW circulating-fuel MSR model: axial-shape correction of β_flow, six-group point
kinetics, and lumped core, primary and secondary thermal nodes (MATLAB R2025a, Simulink 25.1).

| File | Purpose |
|---|---|
| `MSR_Axial_Shape_Beff_System.slx` | Model |
| `MSR_Axial_Shape_Beff_System_Input.m` | Scenario, kinetics and thermal inputs (loaded by the model) |
| `run_MSR_Axial_Shape_Beff_System.m` | Runs the shape-correction OFF/ON pair and writes `results/` |
| `build_MSR_Axial_Shape_Beff_System.m` | Rebuilds the `.slx` from script |

Run in MATLAB from this folder:

```matlab
run_MSR_Axial_Shape_Beff_System
```

The default scenario applies Δz_P = +7.3258 cm and D_L2 = 21.5026% at 30 s. The correlation gives
L_β = 3.1449 Δz_P + 0.1469 D_L2 = 26.197 pcm, which lowers β_flow from 485.628 pcm. The
reference β_i, λ_i and Λ are those of `B1_span120_10zone_allout_reference`. The equivalent shape
reactivity is output for diagnosis only and is not fed back into the kinetics. The thermal
parameters are illustrative values for a transparent demonstration, not design values. The output
of this run is in `data/simulink_time_history.csv` and `data/simulink_summary.csv`.
