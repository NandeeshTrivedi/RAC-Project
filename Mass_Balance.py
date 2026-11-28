from Cycle import get_cycle_data


def calculate_mass_balance(cycle_data=None, **cycle_inputs):
    """Calculate solution flow rates; optionally reuse an existing cycle-data dict."""
    d = dict(cycle_data) if cycle_data is not None else get_cycle_data(**cycle_inputs)

    m_ref = d["m_ref"]
    w_s = d["w_strong"]
    w_w = d["w_weak"]

    denominator = w_s - w_w
    if denominator <= 0:
        raise ValueError("Strong and weak solution concentrations are not physically ordered.")

    m_strong = m_ref * (1.0 - w_w) / denominator
    m_weak = m_strong - m_ref

    total_in = m_strong
    total_out = m_weak + m_ref
    ammonia_in = m_strong * w_s
    ammonia_out = m_weak * w_w + m_ref
    water_in = m_strong * (1.0 - w_s)
    water_out = m_weak * (1.0 - w_w)

    errors = {
        "total": abs(total_in - total_out),
        "ammonia": abs(ammonia_in - ammonia_out),
        "water": abs(water_in - water_out)
    }

    if max(errors.values()) > 1e-9:
        raise ArithmeticError(f"Mass balance failed: {errors}")

    d.update({
        "m_strong": m_strong,
        "m_weak": m_weak,
        "circulation_ratio": m_strong / m_ref,
        "mass_balance_errors": errors
    })
    return d


if __name__ == "__main__":
    d = calculate_mass_balance()
    print("=" * 75)
    print("NH3-H2O ABSORPTION REFRIGERATION SYSTEM - MASS BALANCE")
    print("=" * 75)
    print(f"Generator temperature : {d['T_gen_C']:.2f} °C")
    print(f"High-side pressure     : {d['P_high']:.8f} MPa")
    print(f"Low-side pressure      : {d['P_low']:.8f} MPa")
    print(f"\nStrong solution x/w   : {d['x_strong']:.8f} / {d['w_strong']:.8f}")
    print(f"Weak solution x/w     : {d['x_weak']:.8f} / {d['w_weak']:.8f}")
    print(f"\nRefrigerant flow       : {d['m_ref']:.8f} kg/s")
    print(f"Strong solution flow   : {d['m_strong']:.8f} kg/s")
    print(f"Weak solution flow     : {d['m_weak']:.8f} kg/s")
    print(f"Circulation ratio      : {d['circulation_ratio']:.8f}")
    print("\nMass balance absolute errors [kg/s]")
    for key, value in d["mass_balance_errors"].items():
        print(f"{key.capitalize():>10}: {value:.3e}")
