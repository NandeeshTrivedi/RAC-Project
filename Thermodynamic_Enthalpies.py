from scipy.optimize import brentq
from CoolProp.CoolProp import PropsSI

from Cycle import get_cycle_data
from Mass_Balance import calculate_mass_balance
from Mixture_Enthalpy_Calculation import liquid_enthalpy


RHO_SOLUTION_DEFAULT = 950.0  # kg/m3; engineering assumption
SHX_EFFECTIVENESS_DEFAULT = 0.70


def calculate_state_points(
    cycle_data=None,
    rho_solution=RHO_SOLUTION_DEFAULT,
    shx_effectiveness=SHX_EFFECTIVENESS_DEFAULT,
    **cycle_inputs
):
    """Calculate state-point enthalpies and simplified SHX outlet states."""
    if not 0.0 < shx_effectiveness <= 1.0:
        raise ValueError("SHX effectiveness must be greater than 0 and at most 1.")
    if rho_solution <= 0.0:
        raise ValueError("Solution density must be positive.")

    d = calculate_mass_balance(cycle_data=cycle_data, **cycle_inputs)

    T_evap = d["T_evap"]
    T_cond = d["T_cond"]
    T_abs = d["T_abs"]
    T_gen = d["T_gen"]
    P_low_Pa = d["P_low_Pa"]
    P_high_Pa = d["P_high_Pa"]
    m_ref = d["m_ref"]
    m_strong = d["m_strong"]
    m_weak = d["m_weak"]
    x_strong = d["x_strong"]
    x_weak = d["x_weak"]

    # Anchor CoolProp ammonia enthalpies to the PK liquid enthalpy reference.
    h1_cp = PropsSI("Hmass", "P", P_high_Pa, "Q", 0, "Ammonia") / 1000.0
    h1_pk = liquid_enthalpy(T_cond, 1.0)
    h_offset = h1_pk - h1_cp

    h1 = h1_cp + h_offset
    h2 = h1
    h3_cp = PropsSI("Hmass", "P", P_low_Pa, "Q", 1, "Ammonia") / 1000.0
    h3 = h3_cp + h_offset

    h10_cp = PropsSI("Hmass", "T", T_gen, "P", P_high_Pa, "Ammonia") / 1000.0
    h10 = h10_cp + h_offset

    h4 = liquid_enthalpy(T_abs, x_strong)
    h7 = liquid_enthalpy(T_gen, x_weak)

    delta_P_Pa = P_high_Pa - P_low_Pa
    pump_work_per_kg = delta_P_Pa / (rho_solution * 1000.0)
    h5 = h4 + pump_work_per_kg

    T5 = brentq(lambda T: liquid_enthalpy(T, x_strong) - h5, T_abs, T_gen)

    h_strong_max = liquid_enthalpy(T_gen, x_strong)
    h_weak_min = liquid_enthalpy(T5, x_weak)

    Qmax_strong = m_strong * (h_strong_max - h5)
    Qmax_weak = m_weak * (h7 - h_weak_min)
    Q_SHX_max = min(Qmax_strong, Qmax_weak)

    if Q_SHX_max <= 0.0:
        raise ValueError("Non-positive maximum SHX duty; check state conditions.")

    Q_SHX = shx_effectiveness * Q_SHX_max
    h6 = h5 + Q_SHX / m_strong
    h8 = h7 - Q_SHX / m_weak
    h9 = h8

    T6 = brentq(lambda T: liquid_enthalpy(T, x_strong) - h6, T5, T_gen)
    T8 = brentq(lambda T: liquid_enthalpy(T, x_weak) - h8, T5, T_gen)

    Q_SHX_cold = m_strong * (h6 - h5)
    Q_SHX_hot = m_weak * (h7 - h8)
    SHX_error = abs(Q_SHX_cold - Q_SHX_hot)

    DT_hot_end = T_gen - T6
    DT_cold_end = T8 - T5

    if DT_hot_end <= 0.0 or DT_cold_end <= 0.0:
        raise ValueError(
            "SHX temperature cross detected: "
            f"hot-end approach={DT_hot_end:.4f} K, "
            f"cold-end approach={DT_cold_end:.4f} K."
        )

    d.update({
        "h1": h1, "h2": h2, "h3": h3,
        "h4": h4, "h5": h5, "h6": h6,
        "h7": h7, "h8": h8, "h9": h9, "h10": h10,
        "T5": T5, "T6": T6, "T7": T_gen, "T8": T8,
        "h_offset": h_offset,
        "h1_coolprop_unshifted": h1_cp,
        "h3_coolprop_unshifted": h3_cp,
        "h10_coolprop_unshifted": h10_cp,
        "Q_SHX_max": Q_SHX_max,
        "Q_SHX": Q_SHX,
        "Qmax_strong": Qmax_strong,
        "Qmax_weak": Qmax_weak,
        "Q_SHX_cold": Q_SHX_cold,
        "Q_SHX_hot": Q_SHX_hot,
        "SHX_error": SHX_error,
        "DT_hot_end": DT_hot_end,
        "DT_cold_end": DT_cold_end,
        "epsilon_SHX": shx_effectiveness,
        "rho_solution": rho_solution
    })
    return d


if __name__ == "__main__":
    d = calculate_state_points()
    print("State-point enthalpies and SHX calculated.")
    for i in range(1, 11):
        print(f"State {i:02d}: h = {d[f'h{i}']:.4f} kJ/kg")
