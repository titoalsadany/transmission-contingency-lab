# Technischer Bericht

Deutsch | [English](engineering-report.md)

## Netz und Betriebspunkte

Vier 380-kV-Knoten sind über fünf Freileitungen verbunden. Zwei Transformatorpaare mit je 2 × 250 MVA versorgen zwei 110-kV-Lastknoten. Das externe Netz ist an HV_A angeschlossen. Ein Erzeuger an HV_C speist nur Wirkleistung ein.

| Betriebspunkt | Last LV_A | Last LV_B | Einspeisung HV_C |
|---|---:|---:|---:|
| Grundlast | 150 MW, 50 Mvar | 180 MW, 60 Mvar | 200 MW |
| Spitzenlast (150 %) | 225 MW, 75 Mvar | 270 MW, 90 Mvar | 200 MW |
| Hohe Einspeisung (60 %) | 90 MW, 30 Mvar | 108 MW, 36 Mvar | 400 MW |
| Schwachlast (30 %) | 45 MW, 15 Mvar | 54 MW, 18 Mvar | 200 MW |

Für die Transformatoren habe ich angenommen: 14 % Kurzschlussspannung, 0,4 % ohmscher Anteil, 0,1 % Leerlaufstrom, 100 kW Eisenverluste, Schaltgruppe Yy0. Für die Leitungen: 0,03 + j0,3 Ω/km, 12 nF/km, 1,5 kA.

## Ausfall von T2_A bei Spitzenlast

T1_A trägt dann die gesamte Last an LV_B. NEPLAN und Python liefern gerundet dieselben Werte.

| T1_A | Minimale Spannung | Auslastung | In NEPLAN geprüft |
|---|---:|---:|---|
| 250 MVA | 91,84 % | 122,97 % | Ja |
| 250 MVA, 90 Mvar an LV_B kompensiert | 97,35 % | 109,84 % | Nein |
| 315 MVA | 93,82 % | 95,66 % | Nein |
| 400 MVA | 95,27 % | 74,26 % | Ja |
| 500 MVA | 96,26 % | 58,84 % | Nein |

Die Kompensation hebt die Spannung, weil weniger Blindleistung über die Transformatorreaktanz fließt. Die Überlast bleibt, weil schon 270 MW mehr als 250 MVA sind. Ich habe eine ideale Kompensation angenommen und kein reales Gerät ausgelegt.

In Mittelstellung ist 400 MVA die kleinste getestete Leistung, die bei diesem einen Ausfall beide Grenzen einhält.

## Alle Einfachausfälle

Wird nur T1_A ersetzt, bleibt T2_A bei 250 MVA. Fällt T1_A aus, tritt die ursprüngliche Verletzung wieder auf: 91,84 % Spannung und 122,97 % Auslastung. Auch das andere Transformatorpaar überschreitet die Grenzen, mit 100,80 % Auslastung beim Ausfall von T3_B oder T4_B.

Deshalb habe ich in der [Verstärkungsstudie](../src/reinforcement_study.py) sechs Varianten bei neun Ausfällen und vier Betriebspunkten geprüft. Zwei Varianten bestehen überall:

- **4 × 315 MVA mit Stufe −2,5 %** auf der 380-kV-Seite. Der knappste Fall ist 104,95 % Spannung bei Schwachlast und Ausfall von L_AB. Bei Spitzenlast beträgt die höchste Auslastung 95,32 %.
- **4 × 400 MVA in Mittelstellung.** Der knappste Fall ist 95,30 % Spannung bei Spitzenlast.

Die 315-MVA-Variante braucht weniger Transformatorleistung, hängt aber von der Stufenstellung ab. Kosten habe ich nicht verglichen. Welche Variante die bessere ist, kann ich deshalb nicht sagen.

## Definition der Auslastung

Die Transformatorauslastung ist Scheinleistung geteilt durch Nennleistung. Damit ergeben sich die NEPLAN-Werte. Bezogen auf den Strom ist die Auslastung bei niedriger Spannung höher: 124,03 % statt 122,97 % beim Ausfall von T2_A im Ausgangsnetz. Bei der Variante 4 × 315 MVA mit Stufe ändert sich bei Spitzenlast kein Ergebnis durch die Wahl der Definition.

## Prüfungen

- **Grundfall:** Die Knotenspannungen weichen höchstens 1,2 × 10⁻¹⁰ p.u. vom NEPLAN-Export ab. Der Export und die NEPLAN-Projektdateien sind nicht veröffentlicht. Bei den Klemmenwerten ist nur der gespeicherte Vergleich enthalten, nicht das Skript.
- **Ausfall von T2_A in NEPLAN:** Ich habe vier Fälle bei Spitzenlast gerechnet. Leistung und Strom [in den Ergebnissen](../results/neplan_t2_outage.csv) weichen weniger als 0,001 kW und 0,0001 A von Python ab. Bei den beiden Lösungen habe ich auch alle Leitungen und [Knotenspannungen](../results/neplan_t2_outage_voltages.csv) verglichen.

  | Fall | Spannung LV_B | Auslastung T1_A | Gesamtverluste | Winkel an T1_A |
  |---|---:|---:|---:|---:|
  | Ausgangsnetz, 4 × 250 MVA | 91,838 % | 122,97 % | 3.284,95 kW | 9,464° |
  | T1_A mit 400 MVA | 95,270 % | 74,26 % | 2.613,89 kW | 5,67° |
  | 4 × 315 MVA, Stufe −2,5 % | 96,609 % | 95,32 % | 2.720,93 kW | 6,936° |
  | 4 × 400 MVA | 95,305 % | 74,25 % | 2.424,22 kW | 5,670° |

- **Stufenstellung:** NEPLAN rechnet mit einer Stufe von 2,5 % in Stellung −1, Python mit zwei Stufen von 1,25 %. Das Übersetzungsverhältnis ist gleich.
- **Auslastungsgrenzen in NEPLAN:** NEPLAN berechnet die Auslastung aus einem eigenen Grenzwert, nicht direkt aus der Nennleistung. Nach einer Änderung der Nennleistung übernehme ich die Grenzen mit „Get from Sr“ und rechne den Lastfluss neu.
- **Alle anderen Fälle:** nur Python. Die Tests rechnen die 240 Verstärkungsfälle mit einem zweiten Löser ohne pandapower nach.

## Offene Punkte

- NEPLAN führt jeden Transformator unter „Elements with delta angle violation“ auf. Die Werte sind der Spannungswinkel zwischen der 380- und der 110-kV-Seite, und Python liefert dieselben. Dieser Winkel ist normal: Er wächst mit der Wirkleistung und der Transformatorreaktanz und ist deshalb bei größeren Einheiten kleiner. Selbst 2,291° werden gemeldet, der Grenzwert muss also darunter liegen. Die Einstellung muss ich noch prüfen.
- Für die beiden Lösungen deckt NEPLAN nur den Ausfall von T2_A bei Spitzenlast ab. Die anderen Ausfälle und Betriebspunkte stammen aus Python.
- Ein automatischer Stufensteller wäre der nächste Schritt für das Modell.
- Kurzschluss, Schutz, dynamische Stabilität und Kosten habe ich nicht untersucht.
