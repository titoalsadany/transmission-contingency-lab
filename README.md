# Transmission Contingency Lab

[Deutsch](README.de.md) | English

I wanted to know what happens to a small 380/110 kV network when a transformer fails at peak load, and what it takes to fix it.

My first idea was to replace one overloaded 250 MVA transformer with a 400 MVA unit. That works until the new transformer is the one that fails. So I tested every single outage and looked for a solution that survives all nine.

![Network diagram](images/network.svg)

## What I found

My limits are voltage 0.95 to 1.05 pu and loading at most 100%. These are the worst values at peak load over the intact network and all nine single outages:

| Transformers | Failed outages | Lowest voltage | Highest loading |
|---|---:|---:|---:|
| Original, 4 × 250 MVA | 5 of 9 | 91.84% | 122.97% |
| T1_A replaced by 400 MVA | 3 of 9 | 91.84% | 122.97% |
| T1_A and T2_A replaced by 400 MVA | 2 of 9 | 93.60% | 100.79% |
| 4 × 315 MVA | 3 of 9 | 93.84% | 95.65% |
| **4 × 315 MVA, tap at −2.5%** | **0 of 9** | **96.61%** | **95.32%** |
| **4 × 400 MVA** | **0 of 9** | **95.30%** | **74.25%** |

- With only T1_A at 400 MVA, losing T1_A puts the old 250 MVA transformer back at 122.97%.
- Changing the tap fixes the voltage, so 315 MVA units are enough.
- Both solutions also pass at base load, high generation and low load. The margins are small: with 315 MVA, voltage reaches 104.95% at low load and my limit is 105%.

## How I checked it

| Case | NEPLAN | Python |
|---|---|---|
| Base case, all bus voltages and branch terminals | Numerical export | Agrees to 1.2 × 10⁻¹⁰ pu voltage |
| Peak load, T2_A out: original, T1_A at 400 MVA, and both solutions | [Results](results/neplan_t2_outage.csv) | Agrees to within 0.001 kW and 0.0001 A |
| Original network, 27 outage and 3 intact cases | Not run | pandapower |
| Reinforcement options, 240 cases | Only the T2_A cases above | pandapower, checked against a second solver in the tests |

NEPLAN with T2_A out at peak load. Left: T1_A at 250 MVA, overloaded and with low voltage at LV_B. Right: T1_A at 400 MVA.

<img src="images/neplan-t2-outage-250mva.webp" width="400" alt="NEPLAN, T1_A at 250 MVA: 122.97% loading, 91.838% voltage"> <img src="images/neplan-t2-outage-400mva.webp" width="400" alt="NEPLAN, T1_A at 400 MVA: 74.26% loading, 95.270% voltage">

The two solutions for the same outage. Left: 4 × 315 MVA with the tap at −2.5%. Right: 4 × 400 MVA.

<img src="images/neplan-t2-outage-4x315mva-tap.webp" width="400" alt="NEPLAN, 4 × 315 MVA with tap at −2.5%: 95.32% loading, 96.609% voltage"> <img src="images/neplan-t2-outage-4x400mva.webp" width="400" alt="NEPLAN, 4 × 400 MVA: 74.25% loading, 95.305% voltage">

[Full NEPLAN diagram, T1_A at 400 MVA](images/neplan-400mva-diagram.webp)

## Run it

Use Python 3.12.

```sh
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python src/security_screen.py
python src/compare_mitigations.py
python src/reinforcement_study.py
python -m unittest discover tests
```

## Files

- [Engineering report](docs/engineering-report.md)
- [Network model](src/network_model.py) and [reinforcement study](src/reinforcement_study.py)
- [Reinforcement summary](results/reinforcement_summary.csv) and [all 240 cases](results/reinforcement_cases.csv)
- [Original network, 30 cases](results/security_screen.csv)
- [Options for the T2_A outage](results/mitigation_options.csv)
- [Excel workbook in German](results/Transmission-Contingency-Lab-Ergebnisse-DE.xlsx)

## What this study does not cover

- I made up the network and assumed all equipment data. I did not compare costs.
- The tap stays in one position for every load level. I did not model an automatic tap changer.
- NEPLAN flags the voltage angle across every transformer, even at 2.3°. The angles are the same in Python, so I think the limit in NEPLAN is set very low. I still need to check that setting.
- In NEPLAN I ran only the loss of T2_A for the two solutions. The other outages come from Python.
- I did not look at short circuits, protection or dynamic stability.

I used AI help for the Python simulation.
