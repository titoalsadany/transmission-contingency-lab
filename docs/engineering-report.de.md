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

Deshalb habe ich in der [Verstärkungsstudie](../src/reinforcement_study.py) acht Varianten bei neun Ausfällen und vier Betriebspunkten geprüft. Drei Varianten bestehen überall:

- **4 × 315 MVA mit Stufe −1,25 %** auf der 380-kV-Seite. Die Spannung bleibt zwischen 95,21 % (Spitzenlast, Ausfall von T1_A oder T2_A) und 103,61 % (Schwachlast, Ausfall von L_AB). Die höchste Auslastung beträgt 95,49 %.
- **4 × 315 MVA mit Stufe −2,5 %.** Der knappste Fall ist 104,95 % Spannung bei Schwachlast und Ausfall von L_AB. Bei Spitzenlast beträgt die höchste Auslastung 95,32 %.
- **4 × 400 MVA in Mittelstellung.** Der knappste Fall ist 95,30 % Spannung bei Spitzenlast.

Ich würde −1,25 % nehmen. Der kleinste Abstand zu einer Spannungsgrenze beträgt dann 0,21 Prozentpunkte statt 0,05 bei −2,5 %.

Ich habe auch 315 MVA nur für T1_A und T2_A probiert, mit allen vier Stufen auf −1,25 %. Das scheitert bei Spitzenlast zweimal: Fällt T3_B oder T4_B aus, erreicht der verbleibende Transformator mit 250 MVA 100,60 % und LV_A sinkt auf 94,96 %.

Die Varianten mit 315 MVA brauchen weniger Transformatorleistung, hängen aber von der Stufenstellung ab. Kosten habe ich nicht verglichen.

## Automatischer Stufensteller

In [dieser Studie](../src/tap_changer.py) verstellen sich beide Transformatoren an einem 110-kV-Knoten gemeinsam, jeweils um eine Stufe von 1,25 %, bis die Spannung höchstens 1 % vom Nennwert abweicht. Der Bereich beträgt ±8 Stufen. Ich habe alle neun Ausfälle und das ungestörte Netz bei vier Betriebspunkten gerechnet, zusammen 80 Fälle.

| Transformatoren | Nicht bestandene Ausfälle bei Spitzenlast | Niedrigste Spannung | Höchste Auslastung | Genutzte Stufen, alle Fälle |
|---|---:|---:|---:|---|
| 4 × 250 MVA | 4 von 9 | 97,33 % | 121,49 % | −5 bis +1 |
| 4 × 315 MVA | 0 von 9 | 97,55 % | 95,01 % | −4 bis +2 |

Das Spannungsproblem verschwindet in beiden Netzen. Die Überlast im Ausgangsnetz bleibt, weil die Last größer ist als der eine verbleibende Transformator. Die niedrigsten Spannungen treten an HV_B beim Ausfall von L_AB auf, und dort hat die Stufe wenig Einfluss.

Das Modell ist stationär. Zeitverzögerungen und die Reihenfolge, in der echte Regler eingreifen, sind nicht enthalten.

## Kurzschluss

Ich habe den größten Anfangs-Kurzschlusswechselstrom bei dreipoligem Fehler an jedem Knoten nach IEC 60909 berechnet, mit Spannungsfaktor c = 1,1 und dem Korrekturfaktor K_T für Transformatoren ([Code](../src/short_circuit.py)). Für das externe Netz habe ich 20.000 MVA Kurzschlussleistung und R/X = 0,1 angenommen.

| Knoten | 4 × 250 MVA | 4 × 315 MVA | 4 × 400 MVA |
|---|---:|---:|---:|
| HV_A | 30,39 kA | 30,39 kA | 30,39 kA |
| HV_B | 11,74 kA | 11,74 kA | 11,74 kA |
| HV_C | 8,36 kA | 8,36 kA | 8,36 kA |
| HV_D | 10,81 kA | 10,81 kA | 10,81 kA |
| LV_A | 13,61 kA | 15,66 kA | 17,87 kA |
| LV_B | 14,01 kA | 16,20 kA | 18,57 kA |

Bei Fehlern auf der 380-kV-Seite tragen die Transformatoren nichts bei, weil es auf der 110-kV-Seite keine Quellen gibt. An LV_B steigt der Strom mit 315 MVA um 16 % und mit 400 MVA um 33 %. In einem echten Netz müsste man das mit den Bemessungswerten der 110-kV-Schaltanlage vergleichen.

Den Erzeuger an HV_C habe ich weggelassen, weil ich keine Kurzschlussdaten für ihn habe. Mit ihm wären die Ströme höher.

## Definition der Auslastung

Die Transformatorauslastung ist Scheinleistung geteilt durch Nennleistung. Damit ergeben sich die NEPLAN-Werte. Bezogen auf den Strom ist die Auslastung bei niedriger Spannung höher: 124,03 % statt 122,97 % beim Ausfall von T2_A im Ausgangsnetz. Bei den beiden Varianten 4 × 315 MVA mit Stufe ändert sich bei Spitzenlast kein Ergebnis durch die Wahl der Definition.

## Prüfungen

- **Grundfall:** Die Knotenspannungen weichen höchstens 1,2 × 10⁻¹⁰ p.u. vom NEPLAN-Export ab. Der Export und die NEPLAN-Projektdateien sind nicht veröffentlicht. Bei den Klemmenwerten ist nur der gespeicherte Vergleich enthalten, nicht das Skript.
- **Ausfall von T2_A in NEPLAN:** Ich habe vier Fälle bei Spitzenlast gerechnet. Leistung und Strom [in den Ergebnissen](../results/neplan_t2_outage.csv) weichen weniger als 0,001 kW und 0,0001 A von Python ab. Bei 4 × 315 MVA mit −2,5 % und 4 × 400 MVA habe ich auch alle Leitungen und [Knotenspannungen](../results/neplan_t2_outage_voltages.csv) verglichen.

  | Fall | Spannung LV_B | Auslastung T1_A | Gesamtverluste |
  |---|---:|---:|---:|
  | Ausgangsnetz, 4 × 250 MVA | 91,838 % | 122,97 % | 3.284,95 kW |
  | T1_A mit 400 MVA | 95,270 % | 74,26 % | 2.613,89 kW |
  | 4 × 315 MVA, Stufe −2,5 % | 96,609 % | 95,32 % | 2.720,93 kW |
  | 4 × 400 MVA | 95,305 % | 74,25 % | 2.424,22 kW |

- **Stufenstellung:** Bei −2,5 % rechnet NEPLAN mit einer Stufe von 2,5 % in Stellung −1, Python mit zwei Stufen von 1,25 %. Das Übersetzungsverhältnis ist gleich. Bei −1,25 % verwenden beide eine Stufe von 1,25 %.
- **4 × 315 MVA mit −1,25 % in NEPLAN:** Ich habe die zwei knappsten Fälle gerechnet, den [Ausfall von T2_A bei Spitzenlast](../results/neplan_check_peak_T2_A_tap_1.25.csv) und den [Ausfall von L_AB bei Schwachlast](../results/neplan_check_low_load_L_AB_tap_1.25.csv). LV_B liegt bei 95,210 % und 103,609 %. Alle Spannungen, Leistungen und Transformatorauslastungen stimmen mit Python überein, die Leistungen auf 0,001 kW und 0,001 kvar genau.
- **Kurzschluss in NEPLAN:** Ich habe alle sechs Knoten für die drei Transformatorgrößen nach IEC 60909 gerechnet. [Alle 18 Ströme](../results/neplan_check_short_circuit.csv) stimmen mit Python überein. GEN_C war auch in NEPLAN ausgeschaltet.
- **Vergleich:** [check_neplan.py](../src/check_neplan.py) liest die Excel-Exporte aus NEPLAN und vergleicht jeden Wert mit diesem Modell.
- **Auslastungsgrenzen in NEPLAN:** NEPLAN berechnet die Auslastung aus einem eigenen Grenzwert, nicht direkt aus der Nennleistung. Nach einer Änderung der Nennleistung übernehme ich die Grenzen mit „Get from Sr“ und rechne den Lastfluss neu.
- **Alle anderen Fälle:** nur Python. Die Tests rechnen die 320 Verstärkungsfälle mit einem zweiten Löser ohne pandapower nach und die Kurzschlussströme mit einer Impedanzmatrix.

## Offene Punkte

- NEPLAN deckt den Ausfall von T2_A bei Spitzenlast ab und für 4 × 315 MVA mit −1,25 % auch den Ausfall von L_AB bei Schwachlast. Die anderen Ausfälle und Betriebspunkte stammen aus Python.
- Den automatischen Stufensteller gibt es nur in Python.
- Schutz, dynamische Stabilität und Kosten habe ich nicht untersucht.
