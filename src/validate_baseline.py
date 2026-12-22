"""Compare base-case bus voltages with a NEPLAN export.

Usage: python src/validate_baseline.py export.xlsx
"Nodes" sheet: name in column A, voltage in % in D, angle in degrees in E.
"""
from pathlib import Path
import sys

import openpyxl
import pandas as pd

from network_model import build, solve


def compare(export):
    rows = list(openpyxl.load_workbook(export, data_only=True)["Nodes"].values)[1:]
    neplan = {row[0]: (float(row[3]) / 100, float(row[4])) for row in rows}
    net = build()
    solve(net)
    output = []
    for index, name in net.bus.name.items():
        voltage, angle = net.res_bus.loc[index, ["vm_pu", "va_degree"]]
        output.append({"bus": name, "neplan_vm_pu": neplan[name][0], "python_vm_pu": voltage,
                       "error_vm_pu": voltage - neplan[name][0], "neplan_angle_deg": neplan[name][1],
                       "python_angle_deg": angle, "error_angle_deg": angle - neplan[name][1]})
    return pd.DataFrame(output)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    table = compare(sys.argv[1])
    table.to_csv(Path(__file__).resolve().parents[1] / "results/baseline_voltage_comparison.csv", index=False)
    print(table.to_string(index=False))
