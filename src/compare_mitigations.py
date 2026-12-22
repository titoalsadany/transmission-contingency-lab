"""Options for T1_A when T2_A is out at peak load."""
from pathlib import Path

import pandas as pd

from network_model import build, disconnect, solve, summarise

# T1_A in MVA, reactive load at LV_B in Mvar (0 = fully compensated)
OPTIONS = [(250, 90), (250, 0), (315, 90), (400, 90), (500, 90)]


def run():
    rows = []
    for rating, reactive_load in OPTIONS:
        net = build(1.5, 200, {"T1_A": rating})
        net.load.loc[net.load.name == "LOAD_B", "q_mvar"] = reactive_load
        disconnect(net, "T2_A")
        solve(net)
        result = summarise(net)
        rows.append({"rating_MVA": rating, "load_B_Q_Mvar": reactive_load,
                     "min_voltage_pu": result["min_voltage_pu"],
                     "max_loading_percent": result["max_loading_percent"],
                     "loss_MW": result["active_loss_MW"]})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    table = run()
    table.to_csv(Path(__file__).resolve().parents[1] / "results/mitigation_options.csv", index=False)
    print(table.to_string(index=False))
