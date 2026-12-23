"""Compare NEPLAN results with this model.

Load flow:     python src/check_neplan.py CASE export.xlsx   (CASE is one of the names in CASES)
Short circuit: python src/check_neplan.py short_circuit 250.xlsx 315.xlsx 400.xlsx
"""
from pathlib import Path
import sys

import openpyxl
import pandas as pd

import short_circuit
from network_model import LINES, TRANSFORMERS, build, disconnect, solve
from reinforcement_study import ALL

CASES = {  # load factor, tap position, outage. All with 4 x 315 MVA and 200 MW at HV_C.
    "peak_T2_A_tap_2.5": (1.5, -2, "T2_A"),
    "peak_T2_A_tap_1.25": (1.5, -1, "T2_A"),
    "low_load_L_AB_tap_1.25": (0.3, -1, "L_AB"),
}
LIMITS = {"voltage_percent": 0.001, "p_MW": 0.001, "q_Mvar": 0.001, "loading_percent": 0.01, "ik_kA": 0.001}


def python_load_flow(case):
    load, tap, outage = CASES[case]
    net = build(load, 200, dict.fromkeys(ALL, 315), tap)
    disconnect(net, outage)
    solve(net)
    values = {(name, "", "voltage_percent"): v * 100 for name, v in zip(net.bus.name, net.res_bus.vm_pu)}
    for elements, table, result, sides in [(LINES, net.line, net.res_line, ("from", "to")),
                                           (TRANSFORMERS, net.trafo, net.res_trafo, ("hv", "lv"))]:
        for name, *_ in elements:
            if name == outage:
                continue
            row = result.loc[table.index[table.name == name][0]]
            for port, side in enumerate(sides, start=1):
                values[name, port, "p_MW"] = row[f"p_{side}_mw"]
                values[name, port, "q_Mvar"] = row[f"q_{side}_mvar"]
            if name.startswith("T"):
                values[name, 1, "loading_percent"] = (row.p_hv_mw**2 + row.q_hv_mvar**2) ** 0.5 / 315 * 100
    return values


def neplan_load_flow(path):
    book = openpyxl.load_workbook(path, data_only=True)

    def rows(sheet):
        header, *data = book[sheet].values
        header = [str(title).split("\n")[0] for title in header]
        return [dict(zip(header, row)) for row in data]

    values = {(row["Name"].strip(), "", "voltage_percent"): row["u"] for row in rows("Nodes")}
    for row in rows("2-Port Elements"):
        name, port = row["Name"].strip(), int(row["Port"])
        values[name, port, "p_MW"] = row["P"]
        values[name, port, "q_Mvar"] = row["Q"]
        if name.startswith("T") and port == 1:
            values[name, 1, "loading_percent"] = row["Loading"]
    return values


def neplan_short_circuit(paths):
    values = {}
    for rating, path in zip(short_circuit.RATINGS, paths):
        for row in openpyxl.load_workbook(path, data_only=True).active.values:
            if row[2] == 0:  # fault distance 0 is the faulted bus, the other rows are contributions
                values[row[0].strip(), rating, "ik_kA"] = row[3]
    return values


def compare(case, paths):
    if case == "short_circuit":
        python = {(row.bus, row.rating_MVA, "ik_kA"): row.ik_kA for row in short_circuit.run().itertuples()}
        neplan = neplan_short_circuit(paths)
    else:
        python, neplan = python_load_flow(case), neplan_load_flow(paths[0])
    table = pd.DataFrame([{"name": key[0], "port_or_rating": key[1], "quantity": key[2],
                           "neplan": neplan.get(key), "python": value} for key, value in python.items()])
    table["neplan"] = table.neplan.astype(float)
    table["difference"] = table.neplan - table.python
    table["match"] = table.difference.abs() <= table.quantity.map(LIMITS)  # a missing value does not match
    return table


if __name__ == "__main__":
    files = {**dict.fromkeys(CASES, 1), "short_circuit": 3}
    if len(sys.argv) < 2 or files.get(sys.argv[1]) != len(sys.argv) - 2:
        sys.exit(__doc__ + "\nCASES: " + ", ".join(CASES))
    table = compare(sys.argv[1], sys.argv[2:])
    print(table.round(4).to_string(index=False))
    if not table.match.all():
        sys.exit(f"\n{(~table.match).sum()} of {len(table)} values are missing or different. Nothing saved.")
    target = Path(__file__).resolve().parents[1] / f"results/neplan_check_{sys.argv[1]}.csv"
    table.to_csv(target, index=False)
    print(f"\nAll {len(table)} values match. Saved to {target}")
