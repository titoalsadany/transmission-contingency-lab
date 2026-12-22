"""Original network at 3 operating points, intact and with each of the 9 single outages."""
from pathlib import Path

import pandas as pd

from network_model import OUTAGES, build, disconnect, solve, summarise

SCENARIOS = [("base", 1.0, 200), ("peak", 1.5, 200), ("high_generation", 0.6, 400)]


def run():
    rows = []
    for scenario, load, generation in SCENARIOS:
        for outage in [None, *OUTAGES]:
            net = build(load, generation)
            if outage:
                disconnect(net, outage)
            solve(net)
            rows.append({"scenario": scenario, "outage": outage or "none", "load_multiplier": load,
                         "generation_MW": generation, **summarise(net)})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    table = run()
    table.to_csv(Path(__file__).resolve().parents[1] / "results/security_screen.csv", index=False)
    print(table.to_string(index=False))
