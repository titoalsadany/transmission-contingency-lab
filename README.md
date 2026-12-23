# Transmission Contingency Lab

[Deutsch](README.de.md) | English

I built this 380/110 kV network in NEPLAN because I wanted to see what happens when a transformer fails at peak load.

T2_A goes out, and T1_A has to carry everything alone. It ends up at 123% loading and the voltage drops to 92%. My first fix was a 400 MVA transformer in place of T1_A, and for this outage it works. But if the new one fails, the old 250 MVA unit is left alone and I am back at 123%.

So I went through every single outage, one by one, until I had something that holds for all nine.

![Network diagram](images/network.svg)

## What I found

I allowed 95 to 105% voltage and at most 100% loading. These are the worst values at peak load:

| Transformers | Failed outages | Lowest voltage | Highest loading |
|---|---:|---:|---:|
| Original, 4 × 250 MVA | 5 of 9 | 91.84% | 122.97% |
| T1_A replaced by 400 MVA | 3 of 9 | 91.84% | 122.97% |
| T1_A and T2_A replaced by 400 MVA | 2 of 9 | 93.60% | 100.79% |
| 4 × 315 MVA | 3 of 9 | 93.84% | 95.65% |
| **4 × 315 MVA, tap at −1.25%** | **0 of 9** | **95.21%** | **95.49%** |
| 4 × 315 MVA, tap at −2.5% | 0 of 9 | 96.61% | 95.32% |
| 4 × 400 MVA | 0 of 9 | 95.30% | 74.25% |

With 315 MVA the loading is fine but the voltage is too low. One tap step fixes that, so I don't need 400 MVA units.

First I had the tap at −2.5%. That also works, but at low load the voltage goes up to 104.95%, almost at the limit. With −1.25% it stays between 95.21 and 103.61%, so I would take that one.

## Can the tap changer do it alone?

A real transformer moves its tap under load, so I tried that too. In the original network the voltage comes back to 99%, but T1_A is still at 121%. So no, the bigger transformers are still needed.

## Short circuit

Bigger transformers also mean more short-circuit current. I calculated it for a three-phase fault at the 110 kV buses:

| Transformers | LV_A | LV_B |
|---|---:|---:|
| 4 × 250 MVA | 13.6 kA | 14.0 kA |
| 4 × 315 MVA | 15.7 kA | 16.2 kA |
| 4 × 400 MVA | 17.9 kA | 18.6 kA |

That is another reason for 315 MVA instead of 400. I assumed 20,000 MVA short-circuit power for the 380 kV grid and left out the generator at HV_C, so the real values would be a bit higher.

## NEPLAN and Python

The most important cases are calculated in NEPLAN and in Python, and the results are the same: the loss of T2_A for five versions of the network, the loss of L_AB at low load, and all short circuits. The rest is only Python, because clicking through 320 cases by hand would take forever.

T2_A out at peak load, with the original 250 MVA and with 4 × 315 MVA:

<img src="images/neplan-t2-outage-250mva.webp" width="380" alt="NEPLAN result with 250 MVA"> <img src="images/neplan-t2-outage-4x315mva-tap-1.25.webp" width="380" alt="NEPLAN result with 4 × 315 MVA">

The low-load case:

<img src="images/neplan-lab-outage-low-load.webp" width="700" alt="NEPLAN result at low load with L_AB out">

## Run it

Use Python 3.12.

```sh
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python src/reinforcement_study.py
python src/tap_changer.py
python src/short_circuit.py
python -m unittest discover tests
```

More details are in the [report](docs/engineering-report.md). All numbers are in [results](results), and there is an [Excel file in German](results/Transmission-Contingency-Lab-Ergebnisse-DE.xlsx).

## What is missing

The network is made up and I assumed all the equipment data. I did not look at costs, protection or stability.

I built the network in NEPLAN myself. For the Python part and the newest NEPLAN runs I used AI help.
