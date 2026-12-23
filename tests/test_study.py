"""Run with: python -m unittest discover tests"""
from pathlib import Path
import sys
import unittest

import numpy as np
import pandas as pd
from scipy.optimize import fsolve

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import compare_mitigations
import reinforcement_study
import check_neplan
import security_screen
import short_circuit
import tap_changer
from network_model import LINES, TRANSFORMERS, build, disconnect, solve

BUSES = ["HV_A", "HV_B", "HV_C", "HV_D", "LV_A", "LV_B"]


def independent_load_flow(load, generation, ratings, tap, outage):
    # nodal equations without pandapower, 100 MVA base
    index = {name: i for i, name in enumerate(BUSES)}
    z_base = 380**2 / 100
    ratio = 1 + 0.0125 * tap
    branches = {}  # from, to, series impedance, total shunt admittance, ratio
    for name, a, b, km in LINES:
        branches[name] = (index[a], index[b], (0.03 + 0.3j) * km / z_base,
                          2j * np.pi * 50 * 12e-9 * km * z_base, 1.0)
    for name, a, b in TRANSFORMERS:
        rating = ratings.get(name, 250)
        z = (0.004 + 1j * np.sqrt(0.14**2 - 0.004**2)) * 100 / rating
        g = 0.1 / rating
        branches[name] = (index[a], index[b], z,
                          (g - 1j * np.sqrt(0.001**2 - g**2)) * rating / 100, ratio)
    branches.pop(outage, None)

    y_bus = np.zeros((6, 6), complex)
    for a, b, z, shunt, n in branches.values():
        y_bus[a, a] += (1 / z + shunt / 2) / n**2
        y_bus[b, b] += 1 / z + shunt / 2
        y_bus[a, b] -= 1 / z / n
        y_bus[b, a] -= 1 / z / n
    power = np.array([0, 0, generation, 0, -(150 + 50j) * load, -(180 + 60j) * load]) / 100

    def mismatch(x):
        v = np.r_[1, x[:5] + 1j * x[5:]]
        error = (v * np.conj(y_bus @ v) - power)[1:]
        return np.r_[error.real, error.imag]

    x = fsolve(mismatch, np.r_[np.ones(5), np.zeros(5)], xtol=1e-12)
    v = np.r_[1, x[:5] + 1j * x[5:]]
    loading = 0
    for name, (a, b, z, shunt, n) in branches.items():
        if name.startswith("T"):
            inner = v[a] / n
            s_high = inner * np.conj((inner - v[b]) / z + shunt / 2 * inner)
            s_low = v[b] * np.conj((v[b] - inner) / z + shunt / 2 * v[b])
            loading = max(loading, 1e4 * max(abs(s_high), abs(s_low)) / ratings.get(name, 250))
        else:
            i_from = abs((v[a] - v[b]) / z + shunt / 2 * v[a])
            i_to = abs((v[b] - v[a]) / z + shunt / 2 * v[b])
            current_ka = max(i_from, i_to) * 100 / (np.sqrt(3) * 380)
            loading = max(loading, 100 * current_ka / 1.5)
    return abs(v).min(), abs(v).max(), loading


def independent_short_circuit(rating):
    # IEC 60909 by hand: impedance matrix in ohm at 380 kV, c = 1.1, transformer correction K_T
    index = {name: i for i, name in enumerate(BUSES)}
    y = np.zeros((6, 6), complex)
    z_grid = 1.1 * 380**2 / short_circuit.GRID_SK_MVA
    x_grid = z_grid / np.sqrt(1 + short_circuit.GRID_RX**2)
    y[0, 0] += 1 / complex(short_circuit.GRID_RX * x_grid, x_grid)
    branches = [(a, b, (0.03 + 0.3j) * km) for _, a, b, km in LINES]
    x_t = np.sqrt(0.14**2 - 0.004**2)
    k_t = 0.95 * 1.1 / (1 + 0.6 * x_t)
    branches += [(a, b, k_t * complex(0.004, x_t) * 380**2 / rating) for _, a, b in TRANSFORMERS]
    for a, b, z in branches:
        i, j = index[a], index[b]
        y[i, i] += 1 / z
        y[j, j] += 1 / z
        y[i, j] -= 1 / z
        y[j, i] -= 1 / z
    z_bus = np.linalg.inv(y)
    return {name: 1.1 * 380 / (np.sqrt(3) * abs(z_bus[i, i])) * (1 if name.startswith("HV") else 380 / 110)
            for name, i in index.items()}


class StudyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table = reinforcement_study.run()
        cls.summary = reinforcement_study.summary(cls.table).set_index(["option", "scenario"])

    def test_all_reinforcement_cases_match_independent_solver(self):
        options = {name: (ratings, tap) for name, ratings, tap in reinforcement_study.OPTIONS}
        scenarios = {name: (load, gen) for name, load, gen in reinforcement_study.SCENARIOS}
        for row in self.table.itertuples():
            with self.subTest(option=row.option, scenario=row.scenario, outage=row.outage):
                low, high, loading = independent_load_flow(
                    *scenarios[row.scenario], *options[row.option], row.outage)
                self.assertAlmostEqual(row.min_voltage_pu, low, places=6)
                self.assertAlmostEqual(row.max_voltage_pu, high, places=6)
                self.assertAlmostEqual(row.max_loading_percent, loading, places=3)

    def test_replacing_one_transformer_does_not_cover_its_own_outage(self):
        case = self.table.query("option == 'T1_A_400' and scenario == 'peak' and outage == 'T1_A'")
        self.assertFalse(case.screen_pass.item())
        self.assertAlmostEqual(case.max_loading_percent.item(), 122.974, places=2)

    def test_only_three_options_survive_every_case(self):
        failed = self.summary.failed_outages.groupby("option").sum()
        self.assertEqual(set(failed[failed == 0].index), {"all_315_tap_-1.25%", "all_315_tap_-2.5%", "all_400"})

    def test_short_circuit_matches_hand_calculation(self):
        for row in short_circuit.run().itertuples():
            with self.subTest(rating=row.rating_MVA, bus=row.bus):
                self.assertAlmostEqual(row.ik_kA, independent_short_circuit(row.rating_MVA)[row.bus], places=3)

    def test_tap_changer_fixes_the_voltage_but_not_the_overload(self):
        table = tap_changer.run()
        original = table[table.option == "original_4x250"]
        self.assertTrue(original.min_voltage_pu.min() >= 0.95 and original.max_voltage_pu.max() <= 1.05)
        self.assertGreater(original.max_loading_percent.max(), 120)
        self.assertTrue(table[table.option == "all_315"].screen_pass.all())

    def test_new_neplan_results_match_the_model(self):
        for case in ["peak_T2_A_tap_1.25", "low_load_L_AB_tap_1.25", "short_circuit"]:
            published = pd.read_csv(ROOT / f"results/neplan_check_{case}.csv", keep_default_na=False)
            if case == "short_circuit":
                python = {(row.bus, row.rating_MVA, "ik_kA"): row.ik_kA for row in short_circuit.run().itertuples()}
            else:
                python = {(name, str(port), quantity): value for (name, port, quantity), value
                          in check_neplan.python_load_flow(case).items()}
            neplan = {(row.name, row.port_or_rating, row.quantity): row.neplan
                      for row in published.itertuples(index=False)}
            self.assertEqual(set(neplan), set(python))
            for key, value in neplan.items():
                with self.subTest(case=case, key=key):
                    self.assertAlmostEqual(value, python[key], places=4)

    def test_published_csv_files_match_the_code(self):
        for name, table in {
            "security_screen": security_screen.run(),
            "mitigation_options": compare_mitigations.run(),
            "tap_changer": tap_changer.run(),
            "short_circuit": short_circuit.run(),
            "reinforcement_cases": self.table,
            "reinforcement_summary": self.summary.reset_index(),
        }.items():
            with self.subTest(file=name):
                published = pd.read_csv(ROOT / f"results/{name}.csv")
                pd.testing.assert_frame_equal(published, table, check_dtype=False, atol=1e-7, rtol=1e-7)

    def test_base_case_matches_recorded_neplan_voltages(self):
        recorded = pd.read_csv(ROOT / "results/baseline_voltage_comparison.csv")
        net = build()
        solve(net)
        np.testing.assert_allclose(net.res_bus.vm_pu, recorded.neplan_vm_pu, atol=1e-8)
        np.testing.assert_allclose(net.res_bus.va_degree, recorded.neplan_angle_deg, atol=1e-6)

    def test_t2_outage_matches_neplan(self):
        options = {name: (ratings, tap) for name, ratings, tap in reinforcement_study.OPTIONS}
        neplan = pd.read_csv(ROOT / "results/neplan_t2_outage.csv")
        voltages = pd.read_csv(ROOT / "results/neplan_t2_outage_voltages.csv")
        ends = {name: (a, b) for name, a, b, *_ in LINES + TRANSFORMERS}
        for case, rows in neplan.groupby("case"):
            net = build(1.5, 200, *options[case])
            disconnect(net, "T2_A")
            solve(net)
            lines = net.res_line.set_index(net.line.name)
            transformers = net.res_trafo.set_index(net.trafo.name)
            buses = net.res_bus.set_index(net.bus.name)
            for row in rows.itertuples():
                is_line = row.element.startswith("L_")
                result = (lines if is_line else transformers).loc[row.element]
                side = (("from", "to") if is_line else ("hv", "lv"))[ends[row.element].index(row.bus)]
                with self.subTest(case=case, element=row.element, bus=row.bus):
                    self.assertLess(abs(result[f"p_{side}_mw"] * 1000 - row.p_kw), 1e-3)
                    self.assertLess(abs(result[f"q_{side}_mvar"] * 1000 - row.q_kvar), 1e-3)
                    self.assertLess(abs(result[f"i_{side}_ka"] * 1000 - row.i_a), 1e-4)
                    self.assertLess(abs(result.pl_mw * 1000 - row.p_loss_kw), 1e-3)
            for row in voltages[voltages.case == case].itertuples():
                with self.subTest(case=case, bus=row.bus):
                    self.assertAlmostEqual(buses.vm_pu[row.bus] * 100, row.voltage_percent, places=5)
                    self.assertAlmostEqual(buses.va_degree[row.bus], row.angle_deg, places=5)


if __name__ == "__main__":
    unittest.main()
