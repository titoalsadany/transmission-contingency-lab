# Transmission Contingency Lab

[Deutsch](README.de.md) | English

I built this 380/110 kV network in NEPLAN because I wanted to see what happens when a transformer fails at peak load.

T2_A goes out, and T1_A has to carry everything alone. It ends up at 123% loading and the voltage drops to 92%. My first fix was a 400 MVA transformer in place of T1_A, and for this outage it works. But if the new one fails, the old 250 MVA unit is left alone and I am back at 123%.

So I went through every single outage, one by one, until I had something that holds for all nine.

![Network diagram](images/network.svg)

## What I found

I allowed 95 to 105% voltage and at most 100% loading. The table shows the worst values at peak load:

| Transformers | Failed outages | Lowest voltage | Highest loading |
|---|---:|---:|---:|
| Original, 4 × 250 MVA | 5 of 9 | 91.84% | 122.97% |
| T1_A replaced by 400 MVA | 3 of 9 | 91.84% | 122.97% |
| T1_A and T2_A replaced by 400 MVA | 2 of 9 | 93.60% | 100.79% |
| 4 × 315 MVA | 3 of 9 | 93.84% | 95.65% |
| **4 × 315 MVA, tap at −2.5%** | **0 of 9** | **96.61%** | **95.32%** |
| **4 × 400 MVA** | **0 of 9** | **95.30%** | **74.25%** |

The tap makes the difference. With 315 MVA the loading is fine but the voltage is too low, and moving the tap by 2.5% fixes it. So I don't need 400 MVA units.

Both solutions also hold at base load, high generation and low load. It gets tight though: with 315 MVA the voltage goes up to 104.95% at low load.

## NEPLAN and Python

I ran the T2_A outage in NEPLAN for four versions of the network and compared the results with pandapower. For all the other outages I used Python, because clicking through 240 cases by hand would take forever.

| Case | NEPLAN | Python |
|---|---|---|
| Base case, all bus voltages and branch terminals | Excel export | Same voltages |
| Peak load, T2_A out: original, T1_A at 400 MVA, and both solutions | [Results](results/neplan_t2_outage.csv) | Same results, less than 0.001 kW apart |
| Original network, 27 outage and 3 intact cases | Not run | pandapower |
| Reinforcement options, 240 cases | Only the T2_A cases above | pandapower, checked against a second solver in the tests |

T2_A out at peak load. On the left T1_A has 250 MVA and is overloaded, on the right it has 400 MVA:

<img src="images/neplan-t2-outage-250mva.webp" width="400" alt="NEPLAN, T1_A at 250 MVA: 122.97% loading, 91.838% voltage"> <img src="images/neplan-t2-outage-400mva.webp" width="400" alt="NEPLAN, T1_A at 400 MVA: 74.26% loading, 95.270% voltage">

The same outage with my two solutions, 4 × 315 MVA with the tap at −2.5% and 4 × 400 MVA:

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

## What is missing

- The network is made up and I assumed all the equipment data. I did not look at costs.
- The tap stays in one position. A real transformer would adjust it under load.
- NEPLAN flags the voltage angle on every transformer, even at 2.3°. Python gives the same angles, so I think the limit in my NEPLAN project is set too low. I still have to check it.
- No short circuit, protection or stability studies yet.

I used AI help for the Python part.
