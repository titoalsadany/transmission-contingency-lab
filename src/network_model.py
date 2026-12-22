"""Six-bus 380/110 kV test network. All equipment data are assumed."""
import pandapower as pp

V_MIN, V_MAX = 0.95, 1.05  # pu
LOADING_MAX = 100.0  # percent

LINES = [  # name, from bus, to bus, length in km
    ("L_AB", "HV_A", "HV_B", 60),
    ("L_BC", "HV_B", "HV_C", 80),
    ("L_CD", "HV_C", "HV_D", 60),
    ("L_DA", "HV_D", "HV_A", 80),
    ("L_BD", "HV_B", "HV_D", 100),
]
TRANSFORMERS = [  # name, 380 kV bus, 110 kV bus
    ("T1_A", "HV_B", "LV_B"),
    ("T2_A", "HV_B", "LV_B"),
    ("T3_B", "HV_D", "LV_A"),
    ("T4_B", "HV_D", "LV_A"),
]
OUTAGES = [name for name, *_ in LINES + TRANSFORMERS]


def build(load_factor=1.0, generation_mw=200.0, ratings_mva=None, tap_position=0):
    # ratings_mva: {name: MVA}, default 250. A negative tap raises the 110 kV voltage.
    ratings_mva = ratings_mva or {}
    net = pp.create_empty_network(sn_mva=100, f_hz=50)
    bus = {
        name: pp.create_bus(net, vn_kv=380 if name.startswith("HV") else 110, name=name)
        for name in ["HV_A", "HV_B", "HV_C", "HV_D", "LV_A", "LV_B"]
    }
    pp.create_ext_grid(net, bus["HV_A"], vm_pu=1.0, va_degree=0, name="GRID_380")
    for name, start, end, length in LINES:
        pp.create_line_from_parameters(
            net, bus[start], bus[end], length_km=length, r_ohm_per_km=0.03,
            x_ohm_per_km=0.3, c_nf_per_km=12, max_i_ka=1.5, name=name,
        )
    for name, high, low in TRANSFORMERS:
        pp.create_transformer_from_parameters(
            net, bus[high], bus[low], sn_mva=ratings_mva.get(name, 250),
            vn_hv_kv=380, vn_lv_kv=110, vk_percent=14, vkr_percent=0.4,
            pfe_kw=100, i0_percent=0.1, shift_degree=0, name=name,
            tap_side="hv", tap_neutral=0, tap_min=-8, tap_max=8,
            tap_step_percent=1.25, tap_pos=tap_position, tap_changer_type="Ratio",
        )
    pp.create_load(net, bus["LV_B"], p_mw=180 * load_factor, q_mvar=60 * load_factor, name="LOAD_B")
    pp.create_load(net, bus["LV_A"], p_mw=150 * load_factor, q_mvar=50 * load_factor, name="LOAD_A")
    pp.create_sgen(net, bus["HV_C"], p_mw=generation_mw, q_mvar=0, sn_mva=500, name="GEN_C")
    return net


def disconnect(net, name):
    table = net.line if name.startswith("L_") else net.trafo
    table.loc[table.name == name, "in_service"] = False


def solve(net):
    # pi model and loading by apparent power, same as NEPLAN
    pp.runpp(net, trafo_model="pi", trafo_loading="power", calculate_voltage_angles=True,
             tolerance_mva=1e-8, numba=False)


def summarise(net):
    voltage = net.res_bus.vm_pu
    loading = max(net.res_line.loading_percent.max(), net.res_trafo.loading_percent.max())
    return {
        "converged": bool(net.converged),
        "min_voltage_pu": float(voltage.min()),
        "max_voltage_pu": float(voltage.max()),
        "max_loading_percent": float(loading),
        "active_loss_MW": float(net.res_line.pl_mw.sum() + net.res_trafo.pl_mw.sum()),
        "screen_pass": bool(voltage.notna().all() and voltage.between(V_MIN, V_MAX).all()
                            and loading <= LOADING_MAX),
    }
