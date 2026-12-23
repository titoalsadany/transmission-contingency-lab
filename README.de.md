# Transmission Contingency Lab

Deutsch | [English](README.md)

Ich habe dieses 380/110-kV-Netz in NEPLAN aufgebaut, weil ich sehen wollte, was passiert, wenn bei Spitzenlast ein Transformator ausfällt.

T2_A fällt aus, und T1_A muss alles allein tragen. Er ist dann zu 123 % ausgelastet und die Spannung sinkt auf 92 %. Zuerst habe ich T1_A durch einen Transformator mit 400 MVA ersetzt, und für diesen Ausfall reicht das. Fällt aber der neue aus, bleibt der alte mit 250 MVA übrig, und ich bin wieder bei 123 %.

Also bin ich alle Ausfälle einzeln durchgegangen, bis ich etwas hatte, das bei allen neun hält.

![Netzplan](images/network.svg)

## Was ich herausgefunden habe

Ich habe 95 bis 105 % Spannung und höchstens 100 % Auslastung zugelassen. Das sind die schlechtesten Werte bei Spitzenlast:

| Transformatoren | Nicht bestandene Ausfälle | Niedrigste Spannung | Höchste Auslastung |
|---|---:|---:|---:|
| Ausgangsnetz, 4 × 250 MVA | 5 von 9 | 91,84 % | 122,97 % |
| T1_A durch 400 MVA ersetzt | 3 von 9 | 91,84 % | 122,97 % |
| T1_A und T2_A durch 400 MVA ersetzt | 2 von 9 | 93,60 % | 100,79 % |
| 4 × 315 MVA | 3 von 9 | 93,84 % | 95,65 % |
| **4 × 315 MVA, Stufe −1,25 %** | **0 von 9** | **95,21 %** | **95,49 %** |
| 4 × 315 MVA, Stufe −2,5 % | 0 von 9 | 96,61 % | 95,32 % |
| 4 × 400 MVA | 0 von 9 | 95,30 % | 74,25 % |

Mit 315 MVA passt die Auslastung, aber die Spannung ist zu niedrig. Eine Stufe weiter ist auch das behoben, 400 MVA braucht man also nicht.

Zuerst hatte ich die Stufe auf −2,5 %. Das geht auch, aber bei Schwachlast steigt die Spannung dann auf 104,95 %, also fast bis zur Grenze. Mit −1,25 % bleibt sie zwischen 95,21 und 103,61 %, deshalb würde ich diese nehmen.

## Reicht der Stufensteller allein?

Ein echter Transformator verstellt seine Stufe unter Last, also habe ich das auch ausprobiert. Im Ausgangsnetz kommt die Spannung damit wieder auf 99 %, aber T1_A ist immer noch zu 121 % ausgelastet. Die größeren Transformatoren braucht man also trotzdem.

## Kurzschluss

Mit größeren Transformatoren steigt auch der Kurzschlussstrom. Ich habe ihn für einen dreipoligen Fehler an den 110-kV-Knoten berechnet:

| Transformatoren | LV_A | LV_B |
|---|---:|---:|
| 4 × 250 MVA | 13,6 kA | 14,0 kA |
| 4 × 315 MVA | 15,7 kA | 16,2 kA |
| 4 × 400 MVA | 17,9 kA | 18,6 kA |

Auch das spricht für 315 statt 400 MVA. Für das 380-kV-Netz habe ich 20.000 MVA Kurzschlussleistung angenommen und den Erzeuger an HV_C weggelassen. Die echten Werte wären also etwas höher.

## NEPLAN und Python

Die wichtigsten Fälle sind in NEPLAN und in Python gerechnet, und die Ergebnisse sind gleich: der Ausfall von T2_A für fünf Varianten des Netzes, der Ausfall von L_AB bei Schwachlast und alle Kurzschlüsse. Der Rest ist nur in Python gerechnet, weil 320 Fälle von Hand ewig dauern würden.

Ausfall von T2_A bei Spitzenlast, mit 250 MVA wie am Anfang und mit 4 × 315 MVA:

<img src="images/neplan-t2-outage-250mva.webp" width="380" alt="NEPLAN-Ergebnis mit 250 MVA"> <img src="images/neplan-t2-outage-4x315mva-tap-1.25.webp" width="380" alt="NEPLAN-Ergebnis mit 4 × 315 MVA">

Der Fall bei Schwachlast:

<img src="images/neplan-lab-outage-low-load.webp" width="700" alt="NEPLAN-Ergebnis bei Schwachlast ohne L_AB">

## Ausführen

Python 3.12 verwenden.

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

Mehr dazu steht im [Bericht](docs/engineering-report.de.md). Alle Zahlen liegen unter [results](results), es gibt auch eine [Excel-Datei](results/Transmission-Contingency-Lab-Ergebnisse-DE.xlsx).

## Was noch fehlt

Das Netz ist erfunden und alle Betriebsmitteldaten sind angenommen. Kosten, Schutz und Stabilität habe ich nicht betrachtet.

Das Netz habe ich selbst in NEPLAN aufgebaut. Beim Python-Teil und bei den neuesten NEPLAN-Rechnungen habe ich KI-Unterstützung genutzt.
