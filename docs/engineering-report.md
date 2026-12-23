# Engineering report

[Deutsch](engineering-report.de.md) | English

## Network and operating points

Four 380 kV buses are connected by five overhead lines. Two pairs of 250 MVA transformers supply two 110 kV load buses. The external grid is connected at HV_A, and a generator at HV_C feeds in active power only.

| Operating point | LV_A load | LV_B load | Generation at HV_C |
|---|---:|---:|---:|
| Base | 150 MW, 50 Mvar | 180 MW, 60 Mvar | 200 MW |
| Peak (150%) | 225 MW, 75 Mvar | 270 MW, 90 Mvar | 200 MW |
| High generation (60%) | 90 MW, 30 Mvar | 108 MW, 36 Mvar | 400 MW |
| Low load (30%) | 45 MW, 15 Mvar | 54 MW, 18 Mvar | 200 MW |

I assumed these transformer data: 14% short-circuit voltage, 0.4% resistive part, 0.1% no-load current, 100 kW core losses, vector group Yy0. For the lines I assumed 0.03 + j0.3 Ω/km, 12 nF/km, 1.5 kA.

## Loss of T2_A at peak load

T1_A then carries all of the load at LV_B. NEPLAN and Python give the same rounded values.

| T1_A | Minimum voltage | Loading | Checked in NEPLAN |
|---|---:|---:|---|
| 250 MVA | 91.84% | 122.97% | Yes |
| 250 MVA, 90 Mvar compensated at LV_B | 97.35% | 109.84% | No |
| 315 MVA | 93.82% | 95.66% | No |
| 400 MVA | 95.27% | 74.26% | Yes |
| 500 MVA | 96.26% | 58.84% | No |

Compensation raises the voltage, because less reactive power flows through the transformer reactance. The overload remains, because 270 MW alone exceeds 250 MVA. I assumed ideal compensation and did not size a real device.

At nominal tap, 400 MVA is the smallest tested rating that meets both limits for this one outage.

## All single outages

Replacing only T1_A leaves T2_A at 250 MVA. If T1_A fails, the original violation returns: 91.84% voltage and 122.97% loading. The other transformer pair also exceeds the limits, with 100.80% loading when T3_B or T4_B fails.

So I tested eight options against nine outages at four operating points in [the reinforcement study](../src/reinforcement_study.py). Three options pass everywhere:

- **4 × 315 MVA with the tap at −1.25%** on the 380 kV side. The voltage stays between 95.21% (peak load, T1_A or T2_A out) and 103.61% (low load, L_AB out). The highest loading is 95.49%.
- **4 × 315 MVA with the tap at −2.5%.** The tightest case is 104.95% voltage at low load with L_AB out. At peak load the highest loading is 95.32%.
- **4 × 400 MVA at nominal tap.** The tightest case is 95.30% voltage at peak load.

I prefer −1.25%. The smallest distance to a voltage limit is 0.21 percentage points instead of 0.05 at −2.5%.

I also tried 315 MVA only for T1_A and T2_A, with all four taps at −1.25%. This fails twice at peak load: when T3_B or T4_B is out, the remaining 250 MVA unit reaches 100.60% and LV_A drops to 94.96%.

The 315 MVA options need less transformer capacity but rely on the tap position. I did not compare costs.

## Automatic tap changer

In [this study](../src/tap_changer.py) both transformers at a 110 kV bus move together, one step of 1.25% at a time, until the voltage is within ±1% of nominal. The range is ±8 steps. I ran all nine outages and the intact network at four operating points, 80 cases in total.

| Transformers | Failed outages at peak load | Lowest voltage | Highest loading | Tap positions used, all cases |
|---|---:|---:|---:|---|
| 4 × 250 MVA | 4 of 9 | 97.33% | 121.49% | −5 to +1 |
| 4 × 315 MVA | 0 of 9 | 97.55% | 95.01% | −4 to +2 |

The voltage problem disappears in both networks. The overload in the original network stays, because the load is larger than the one remaining transformer. The lowest voltages are at HV_B with L_AB out, where the tap has little influence.

This is a steady-state model. Time delays and the order in which real controllers act are not included.

## Short circuit

I calculated the largest initial short-circuit current for a three-phase fault at every bus with IEC 60909, voltage factor c = 1.1 and the transformer correction factor K_T ([code](../src/short_circuit.py)). I assumed 20,000 MVA short-circuit power and R/X = 0.1 for the external grid.

| Bus | 4 × 250 MVA | 4 × 315 MVA | 4 × 400 MVA |
|---|---:|---:|---:|
| HV_A | 30.39 kA | 30.39 kA | 30.39 kA |
| HV_B | 11.74 kA | 11.74 kA | 11.74 kA |
| HV_C | 8.36 kA | 8.36 kA | 8.36 kA |
| HV_D | 10.81 kA | 10.81 kA | 10.81 kA |
| LV_A | 13.61 kA | 15.66 kA | 17.87 kA |
| LV_B | 14.01 kA | 16.20 kA | 18.57 kA |

The transformers feed no fault at 380 kV, because there are no sources at 110 kV. At LV_B the current rises by 16% with 315 MVA and by 33% with 400 MVA. For a real network this would have to be compared with the ratings of the 110 kV switchgear.

The generator at HV_C is left out because I have no short-circuit data for it. With it the currents would be higher.

## How loading is defined

Transformer loading is apparent power divided by rated power, which reproduces the NEPLAN values. Based on current, loading is higher when voltage is low: 124.03% instead of 122.97% for the loss of T2_A in the original network. None of the pass or fail results at peak load for the 4 × 315 MVA options with a lower tap change between the two definitions.

## Checks

- **Base case:** bus voltages differ from the NEPLAN export by at most 1.2 × 10⁻¹⁰ pu. The export and the NEPLAN project files are not published. For the terminal values, only the saved comparison is included, not the script.
- **T2_A outage in NEPLAN:** I ran four cases at peak load. Power and current [in the results](../results/neplan_t2_outage.csv) match Python to within 0.001 kW and 0.0001 A. For 4 × 315 MVA at −2.5% and 4 × 400 MVA I also compared all lines and [bus voltages](../results/neplan_t2_outage_voltages.csv).

  | Case | LV_B voltage | T1_A loading | Total losses |
  |---|---:|---:|---:|
  | Original, 4 × 250 MVA | 91.838% | 122.97% | 3,284.95 kW |
  | T1_A at 400 MVA | 95.270% | 74.26% | 2,613.89 kW |
  | 4 × 315 MVA, tap at −2.5% | 96.609% | 95.32% | 2,720.93 kW |
  | 4 × 400 MVA | 95.305% | 74.25% | 2,424.22 kW |

- **Tap setting:** For −2.5%, NEPLAN uses one step of 2.5% at position −1, Python two steps of 1.25%. Both give the same ratio. For −1.25%, both use one step of 1.25%.
- **4 × 315 MVA at −1.25% in NEPLAN:** I ran the two tightest cases, [T2_A out at peak load](../results/neplan_check_peak_T2_A_tap_1.25.csv) and [L_AB out at low load](../results/neplan_check_low_load_L_AB_tap_1.25.csv). LV_B is at 95.210% and 103.609%. All voltages, powers and transformer loadings match Python to within 0.001 kW and 0.001 kvar.
- **Short circuit in NEPLAN:** I calculated all six buses for the three transformer sizes with IEC 60909. [All 18 currents](../results/neplan_check_short_circuit.csv) match Python. GEN_C was switched off in NEPLAN too.
- **How I compare:** [check_neplan.py](../src/check_neplan.py) reads the NEPLAN Excel exports and compares every value with this model.
- **Loading limits in NEPLAN:** NEPLAN calculates loading from a separate limit, not directly from the rated power. After changing a transformer's rating, I update its limits with "Get from Sr" and run the load flow again.
- **All other cases:** Python only. The tests recalculate the 320 reinforcement cases with a second solver that does not use pandapower, and the short-circuit currents with an impedance matrix.

## Open points

- NEPLAN covers the loss of T2_A at peak load and, for 4 × 315 MVA at −1.25%, also the loss of L_AB at low load. The other outages and operating points come from Python.
- The automatic tap changer is only in Python.
- I did not look at protection, dynamic stability or cost.
