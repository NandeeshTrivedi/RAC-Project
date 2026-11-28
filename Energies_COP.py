from Thermodynamic_Enthalpies import (
    calculate_state_points,
    RHO_SOLUTION_DEFAULT,
    SHX_EFFECTIVENESS_DEFAULT
)


def calculate_cycle_performance(
    cycle_data=None,
    rho_solution=RHO_SOLUTION_DEFAULT,
    shx_effectiveness=SHX_EFFECTIVENESS_DEFAULT,
    **cycle_inputs
):
    """Calculate component duties, COP and overall energy balance."""
    d = calculate_state_points(
        cycle_data=cycle_data,
        rho_solution=rho_solution,
        shx_effectiveness=shx_effectiveness,
        **cycle_inputs
    )

    mr = d["m_ref"]
    ms = d["m_strong"]
    mw = d["m_weak"]

    h1, h2, h3 = d["h1"], d["h2"], d["h3"]
    h4, h5, h6 = d["h4"], d["h5"], d["h6"]
    h7, h8, h9, h10 = d["h7"], d["h8"], d["h9"], d["h10"]

    Q_generator = mr*h10 + mw*h7 - ms*h6
    Q_condenser = mr*(h10 - h1)
    Q_evaporator = mr*(h3 - h2)
    Q_absorber = mw*h9 + mr*h3 - ms*h4
    W_pump = ms*(h5 - h4)

    if Q_generator <= 0.0:
        raise ValueError("Generator heat input is non-positive.")
    if Q_evaporator <= 0.0:
        raise ValueError("Evaporator cooling duty is non-positive.")
    if Q_condenser <= 0.0 or Q_absorber <= 0.0:
        raise ValueError("Condenser or absorber heat rejection is non-positive.")

    COP_thermal = Q_evaporator / Q_generator
    COP_overall = Q_evaporator / (Q_generator + W_pump)

    energy_input = Q_generator + Q_evaporator + W_pump
    energy_output = Q_condenser + Q_absorber
    energy_error_signed = energy_input - energy_output
    energy_error = abs(energy_error_signed)
    relative_energy_error = energy_error / max(abs(energy_input), 1e-12) * 100.0

    d.update({
        "Q_generator": Q_generator,
        "Q_condenser": Q_condenser,
        "Q_evaporator": Q_evaporator,
        "Q_absorber": Q_absorber,
        "W_pump": W_pump,
        "COP_thermal": COP_thermal,
        "COP_overall": COP_overall,
        "energy_input": energy_input,
        "energy_output": energy_output,
        "energy_error_signed": energy_error_signed,
        "energy_error": energy_error,
        "relative_energy_error": relative_energy_error
    })
    return d


if __name__ == "__main__":
    d = calculate_cycle_performance()
    print(f"Thermal COP: {d['COP_thermal']:.6f}")
    print(f"Overall COP: {d['COP_overall']:.6f}")
    print(f"Energy balance relative error: {d['relative_energy_error']:.6e} %")
