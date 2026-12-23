"""Eight reinforcement options against every single outage at four operating points."""
from pathlib import Path

import pandas as pd

from network_model import OUTAGES, build, disconnect, solve, summarise

ALL = ["T1_A", "T2_A", "T3_B", "T4_B"]
OPTIONS = [  # name, ratings, tap (one step = 1.25 %)
    ("original_4x250", {}, 0),
    ("T1_A_400", {"T1_A": 400}, 0),
    ("T1_A_and_T2_A_400", {"T1_A": 400, "T2_A": 400}, 0),
    ("all_315", dict.fromkeys(ALL, 315), 0),
    ("LV_B_315_tap_-1.25%", {"T1_A": 315, "T2_A": 315}, -1),
    ("all_315_tap_-1.25%", dict.fromkeys(ALL, 315), -1),
    ("all_315_tap_-2.5%", dict.fromkeys(ALL, 315), -2),
    ("all_400", dict.fromkeys(ALL, 400), 0),
]
# low_load: the tap that helps at peak can push the voltage too high here
SCENARIOS = [("base", 1.0, 200), ("peak", 1.5, 200), ("high_generation", 0.6, 400),
             ("low_load", 0.3, 200)]


def run():
    rows = []
    for option, ratings, tap in OPTIONS:
        for scenario, load, generation in SCENARIOS:
            for outage in [None, *OUTAGES]:
                net = build(load, generation, ratings, tap)
                if outage:
                    disconnect(net, outage)
                solve(net)
                rows.append({"option": option, "scenario": scenario, "outage": outage or "none",
                             **summarise(net)})
    return pd.DataFrame(rows)


def summary(table):
    grouped = table.groupby(["option", "scenario"], sort=False)
    return grouped.agg(
        failed_outages=("screen_pass", lambda passed: int((~passed).sum())),
        min_voltage_pu=("min_voltage_pu", "min"),
        max_voltage_pu=("max_voltage_pu", "max"),
        max_loading_percent=("max_loading_percent", "max"),
    ).reset_index()


if __name__ == "__main__":
    results = Path(__file__).resolve().parents[1] / "results"
    table = run()
    table.to_csv(results / "reinforcement_cases.csv", index=False)
    summary(table).to_csv(results / "reinforcement_summary.csv", index=False)
    print(summary(table).to_string(index=False))
