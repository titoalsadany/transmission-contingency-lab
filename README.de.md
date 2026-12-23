# Transmission Contingency Lab

Deutsch | [English](README.md)

Ich habe dieses 380/110-kV-Netz in NEPLAN aufgebaut, weil ich sehen wollte, was passiert, wenn bei Spitzenlast ein Transformator ausfällt.

T2_A fällt aus, und T1_A muss alles allein tragen. Er ist dann zu 123 % ausgelastet und die Spannung sinkt auf 92 %. Zuerst habe ich T1_A durch einen Transformator mit 400 MVA ersetzt, und für diesen Ausfall reicht das. Fällt aber der neue aus, bleibt der alte mit 250 MVA übrig, und ich bin wieder bei 123 %.

Also bin ich alle Ausfälle einzeln durchgegangen, bis ich etwas hatte, das bei allen neun hält.

![Netzplan](images/network.svg)

## Was ich herausgefunden habe

Ich habe 95 bis 105 % Spannung und höchstens 100 % Auslastung zugelassen. Die Tabelle zeigt die schlechtesten Werte bei Spitzenlast:

| Transformatoren | Nicht bestandene Ausfälle | Niedrigste Spannung | Höchste Auslastung |
|---|---:|---:|---:|
| Ausgangsnetz, 4 × 250 MVA | 5 von 9 | 91,84 % | 122,97 % |
| T1_A durch 400 MVA ersetzt | 3 von 9 | 91,84 % | 122,97 % |
| T1_A und T2_A durch 400 MVA ersetzt | 2 von 9 | 93,60 % | 100,79 % |
| 4 × 315 MVA | 3 von 9 | 93,84 % | 95,65 % |
| **4 × 315 MVA, Stufe −2,5 %** | **0 von 9** | **96,61 %** | **95,32 %** |
| **4 × 400 MVA** | **0 von 9** | **95,30 %** | **74,25 %** |

Entscheidend ist die Stufenstellung. Mit 315 MVA passt die Auslastung, aber die Spannung ist zu niedrig. Eine Verstellung um 2,5 % reicht aus, um das zu beheben. 400 MVA braucht man dann nicht.

Beide Lösungen halten auch bei Grundlast, hoher Einspeisung und Schwachlast. Es wird aber knapp: Mit 315 MVA steigt die Spannung bei Schwachlast auf 104,95 %.

## NEPLAN und Python

Den Ausfall von T2_A habe ich in NEPLAN für vier Varianten des Netzes gerechnet und mit pandapower verglichen. Für alle anderen Ausfälle habe ich Python benutzt, weil 240 Fälle von Hand ewig dauern würden.

| Fall | NEPLAN | Python |
|---|---|---|
| Grundfall, alle Knotenspannungen und Klemmenwerte | Excel-Export | Gleiche Spannungen |
| Spitzenlast, T2_A aus: Ausgangsnetz, T1_A mit 400 MVA und beide Lösungen | [Ergebnisse](results/neplan_t2_outage.csv) | Gleiche Ergebnisse, Abweichung unter 0,001 kW |
| Ausgangsnetz, 27 Ausfälle und 3 ungestörte Fälle | Nicht gerechnet | pandapower |
| Verstärkungen, 240 Fälle | Nur die Fälle mit T2_A oben | pandapower, geprüft mit einem zweiten Löser aus den Tests |

Ausfall von T2_A bei Spitzenlast. Links hat T1_A 250 MVA und ist überlastet, rechts hat er 400 MVA:

<img src="images/neplan-t2-outage-250mva.webp" width="400" alt="NEPLAN, T1_A mit 250 MVA: 122,97 % Auslastung, 91,838 % Spannung"> <img src="images/neplan-t2-outage-400mva.webp" width="400" alt="NEPLAN, T1_A mit 400 MVA: 74,26 % Auslastung, 95,270 % Spannung">

Derselbe Ausfall mit meinen beiden Lösungen, 4 × 315 MVA mit Stufe −2,5 % und 4 × 400 MVA:

<img src="images/neplan-t2-outage-4x315mva-tap.webp" width="400" alt="NEPLAN, 4 × 315 MVA mit Stufe −2,5 %: 95,32 % Auslastung, 96,609 % Spannung"> <img src="images/neplan-t2-outage-4x400mva.webp" width="400" alt="NEPLAN, 4 × 400 MVA: 74,25 % Auslastung, 95,305 % Spannung">

[Ganzer NEPLAN-Netzplan, T1_A mit 400 MVA](images/neplan-400mva-diagram.webp)

## Berechnungen ausführen

Python 3.12 verwenden.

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

## Dateien

- [Technischer Bericht](docs/engineering-report.de.md)
- [Netzmodell](src/network_model.py) und [Verstärkungsstudie](src/reinforcement_study.py)
- [Zusammenfassung der Verstärkungen](results/reinforcement_summary.csv) und [alle 240 Fälle](results/reinforcement_cases.csv)
- [Ausgangsnetz, 30 Fälle](results/security_screen.csv)
- [Maßnahmen beim Ausfall von T2_A](results/mitigation_options.csv)
- [Ergebnisse als Excel-Datei](results/Transmission-Contingency-Lab-Ergebnisse-DE.xlsx)

## Was noch fehlt

- Das Netz ist erfunden und alle Betriebsmitteldaten sind angenommen. Kosten habe ich nicht betrachtet.
- Die Stufe bleibt in einer Stellung. Ein echter Transformator würde sie unter Last anpassen.
- NEPLAN meldet den Spannungswinkel an jedem Transformator, auch bei 2,3°. Python liefert dieselben Winkel. Ich vermute, dass der Grenzwert in meinem NEPLAN-Projekt zu niedrig eingestellt ist, und muss das noch prüfen.
- Kurzschluss, Schutz und Stabilität fehlen noch.

Beim Python-Teil habe ich KI-Unterstützung genutzt.
