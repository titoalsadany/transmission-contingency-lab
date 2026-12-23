# Transmission Contingency Lab

Deutsch | [English](README.md)

Ich wollte wissen, was in einem kleinen 380/110-kV-Netz passiert, wenn bei Spitzenlast ein Transformator ausfällt, und was man dagegen tun kann.

Meine erste Idee war, einen überlasteten 250-MVA-Transformator durch einen mit 400 MVA zu ersetzen. Das funktioniert, bis der neue Transformator selbst ausfällt. Deshalb habe ich jeden Einfachausfall geprüft und eine Lösung gesucht, die alle neun übersteht.

![Netzplan](images/network.svg)

## Was ich herausgefunden habe

Meine Grenzen sind 0,95 bis 1,05 p.u. Spannung und höchstens 100 % Auslastung. Das sind die schlechtesten Werte bei Spitzenlast über das ungestörte Netz und alle neun Einfachausfälle:

| Transformatoren | Nicht bestandene Ausfälle | Niedrigste Spannung | Höchste Auslastung |
|---|---:|---:|---:|
| Ausgangsnetz, 4 × 250 MVA | 5 von 9 | 91,84 % | 122,97 % |
| T1_A durch 400 MVA ersetzt | 3 von 9 | 91,84 % | 122,97 % |
| T1_A und T2_A durch 400 MVA ersetzt | 2 von 9 | 93,60 % | 100,79 % |
| 4 × 315 MVA | 3 von 9 | 93,84 % | 95,65 % |
| **4 × 315 MVA, Stufe −2,5 %** | **0 von 9** | **96,61 %** | **95,32 %** |
| **4 × 400 MVA** | **0 von 9** | **95,30 %** | **74,25 %** |

- Hat nur T1_A 400 MVA und fällt T1_A aus, ist der alte 250-MVA-Transformator wieder zu 122,97 % ausgelastet.
- Eine andere Stufenstellung löst das Spannungsproblem. Deshalb reichen Transformatoren mit 315 MVA.
- Beide Lösungen bestehen auch bei Grundlast, hoher Einspeisung und Schwachlast. Die Reserven sind klein: Mit 315 MVA steigt die Spannung bei Schwachlast auf 104,95 %, meine Grenze liegt bei 105 %.

## Wie ich es geprüft habe

| Fall | NEPLAN | Python |
|---|---|---|
| Grundfall, alle Knotenspannungen und Klemmenwerte | Numerischer Export | Abweichung der Spannung höchstens 1,2 × 10⁻¹⁰ p.u. |
| Spitzenlast, T2_A aus: Ausgangsnetz, T1_A mit 400 MVA und beide Lösungen | [Ergebnisse](results/neplan_t2_outage.csv) | Abweichung unter 0,001 kW und 0,0001 A |
| Ausgangsnetz, 27 Ausfälle und 3 ungestörte Fälle | Nicht gerechnet | pandapower |
| Verstärkungen, 240 Fälle | Nur die Fälle mit T2_A oben | pandapower, geprüft mit einem zweiten Löser aus den Tests |

NEPLAN bei Spitzenlast ohne T2_A. Links: T1_A mit 250 MVA, überlastet und mit zu niedriger Spannung an LV_B. Rechts: T1_A mit 400 MVA.

<img src="images/neplan-t2-outage-250mva.webp" width="400" alt="NEPLAN, T1_A mit 250 MVA: 122,97 % Auslastung, 91,838 % Spannung"> <img src="images/neplan-t2-outage-400mva.webp" width="400" alt="NEPLAN, T1_A mit 400 MVA: 74,26 % Auslastung, 95,270 % Spannung">

Die beiden Lösungen beim selben Ausfall. Links: 4 × 315 MVA mit Stufe −2,5 %. Rechts: 4 × 400 MVA.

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

## Was die Studie nicht abdeckt

- Das Netz ist erfunden und alle Betriebsmitteldaten sind angenommen. Kosten habe ich nicht verglichen.
- Die Stufe steht für alle Lastfälle fest. Einen automatischen Stufensteller habe ich nicht modelliert.
- NEPLAN meldet den Spannungswinkel an jedem Transformator, auch bei nur 2,3°. Python liefert dieselben Winkel. Ich vermute deshalb, dass der Grenzwert in NEPLAN sehr niedrig eingestellt ist. Das muss ich noch prüfen.
- In NEPLAN habe ich für die beiden Lösungen nur den Ausfall von T2_A gerechnet. Die anderen Ausfälle stammen aus Python.
- Kurzschluss, Schutz und dynamische Stabilität habe ich nicht untersucht.

Bei der Python-Simulation habe ich KI-Unterstützung genutzt.
