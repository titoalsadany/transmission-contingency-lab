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

So I tested six options against nine outages at four operating points in [the reinforcement study](../src/reinforcement_study.py). Two options pass everywhere:

- **4 × 315 MVA with the tap at −2.5%** on the 380 kV side. The tightest case is 104.95% voltage at low load with L_AB out. At peak load the highest loading is 95.32%.
- **4 × 400 MVA at nominal tap.** The tightest case is 95.30% voltage at peak load.

The 315 MVA option needs less transformer capacity but relies on the tap position. I did not compare costs, so I can't say which one is the better choice.

## How loading is defined

Transformer loading is apparent power divided by rated power, which reproduces the NEPLAN values. Based on current, loading is higher when voltage is low: 124.03% instead of 122.97% for the loss of T2_A in the original network. None of the pass or fail results at peak load for the 4 × 315 MVA option with tap change between the two definitions.

## Checks

- **Base case:** bus voltages differ from the NEPLAN export by at most 1.2 × 10⁻¹⁰ pu. The export and the NEPLAN project files are not published. For the terminal values, only the saved comparison is included, not the script.
- **T2_A outage in NEPLAN:** I ran four cases at peak load. Power and current [in the results](../results/neplan_t2_outage.csv) match Python to within 0.001 kW and 0.0001 A. For the two solutions I also compared all lines and [bus voltages](../results/neplan_t2_outage_voltages.csv).

  | Case | LV_B voltage | T1_A loading | Total losses | Angle across T1_A |
  |---|---:|---:|---:|---:|
  | Original, 4 × 250 MVA | 91.838% | 122.97% | 3,284.95 kW | 9.464° |
  | T1_A at 400 MVA | 95.270% | 74.26% | 2,613.89 kW | 5.67° |
  | 4 × 315 MVA, tap at −2.5% | 96.609% | 95.32% | 2,720.93 kW | 6.936° |
  | 4 × 400 MVA | 95.305% | 74.25% | 2,424.22 kW | 5.670° |

- **Tap setting:** NEPLAN uses one step of 2.5% at position −1, Python two steps of 1.25%. Both give the same ratio.
- **Loading limits in NEPLAN:** NEPLAN calculates loading from a separate limit, not directly from the rated power. After changing a transformer's rating, I update its limits with "Get from Sr" and run the load flow again.
- **All other cases:** Python only. The tests recalculate the 240 reinforcement cases with a second solver that does not use pandapower.

## Open points

- NEPLAN lists every transformer under "Elements with delta angle violation". The values are the voltage angle between the 380 and 110 kV sides, and Python gives the same ones. This angle is normal: it grows with the active power and the transformer reactance, so larger units have a smaller one. Even 2.291° is flagged, so the limit must be set below that. I still need to check the setting.
- For the two solutions, NEPLAN covers only the loss of T2_A at peak load. The other outages and operating points come from Python.
- An automatic tap changer would be the next step for the model.
- I did not look at short circuits, protection, dynamic stability or cost.
