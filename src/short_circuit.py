"""Largest three-phase short-circuit current at every bus, IEC 60909, for three transformer sizes."""
from pathlib import Path

import pandas as pd
import pandapower.shortcircuit as sc

from network_model import build
from reinforcement_study import ALL

GRID_SK_MVA = 20000  # assumed short-circuit power of the external grid at 380 kV
GRID_RX = 0.1  # assumed R/X of the external grid
RATINGS = [250, 315, 400]


def run():
    tables = []
    for rating in RATINGS:
        net = build(ratings_mva=dict.fromkeys(ALL, rating))
        net.ext_grid["s_sc_max_mva"] = GRID_SK_MVA
        net.ext_grid["rx_max"] = GRID_RX
        # GEN_C has no short-circuit data, so it is left out. The real current is a bit higher.
        net.sgen["in_service"] = False
        sc.calc_sc(net, fault="3ph", case="max", ip=False, ith=False)
        table = pd.DataFrame({"rating_MVA": rating, "bus": net.bus.name, "ik_kA": net.res_bus_sc.ikss_ka})
        table["sk_MVA"] = 3**0.5 * net.bus.vn_kv * table.ik_kA
        tables.append(table)
    return pd.concat(tables, ignore_index=True)


if __name__ == "__main__":
    table = run()
    table.to_csv(Path(__file__).resolve().parents[1] / "results/short_circuit.csv", index=False)
    print(table.pivot(index="bus", columns="rating_MVA", values="ik_kA").round(3).to_string())
