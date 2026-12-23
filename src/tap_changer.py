"""Every single outage again, but with transformers that adjust their tap under load."""
from pathlib import Path

import pandas as pd

from network_model import OUTAGES, TRANSFORMERS, build, disconnect, solve, summarise
from reinforcement_study import ALL, SCENARIOS

TARGET = 1.0  # pu at the 110 kV bus
DEADBAND = 0.01  # larger than half a step, otherwise the tap jumps back and forth
OPTIONS = [("original_4x250", {}), ("all_315", dict.fromkeys(ALL, 315))]


def adjust_taps(net, max_moves=50):
    """Move both transformers at a 110 kV bus one step at a time until the voltage is close to the target."""
    for _ in range(max_moves):
        solve(net)
        voltage = net.res_bus.vm_pu.set_axis(net.bus.name)
        moved = False
        for bus in ("LV_A", "LV_B"):
            names = [name for name, _, low in TRANSFORMERS if low == bus]
            pair = net.trafo[net.trafo.name.isin(names)]
            error = voltage[bus] - TARGET
            step = 1 if error > DEADBAND else -1 if error < -DEADBAND else 0
            position = pair.tap_pos.iloc[0] + step
            if step and pair.tap_min.iloc[0] <= position <= pair.tap_max.iloc[0]:
                net.trafo.loc[pair.index, "tap_pos"] = position
                moved = True
        if not moved:
            return
    raise RuntimeError("the tap position did not settle")


def run():
    rows = []
    for option, ratings in OPTIONS:
        for scenario, load, generation in SCENARIOS:
            for outage in [None, *OUTAGES]:
                net = build(load, generation, ratings)
                if outage:
                    disconnect(net, outage)
                adjust_taps(net)
                taps = net.trafo.set_index("name").tap_pos
                rows.append({"option": option, "scenario": scenario, "outage": outage or "none",
                             "tap_LV_B": int(taps["T1_A"]), "tap_LV_A": int(taps["T3_B"]), **summarise(net)})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    table = run()
    table.to_csv(Path(__file__).resolve().parents[1] / "results/tap_changer.csv", index=False)
    print(table.groupby(["option", "scenario"], sort=False).agg(
        failed=("screen_pass", lambda p: int((~p).sum())), v_min=("min_voltage_pu", "min"),
        v_max=("max_voltage_pu", "max"), loading=("max_loading_percent", "max"),
        tap_low=("tap_LV_B", "min"), tap_high=("tap_LV_B", "max")).to_string())
