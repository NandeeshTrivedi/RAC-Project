from scipy.optimize import brentq
from CoolProp.CoolProp import PropsSI

from Temp_Correlations import bubble_point_temperature
from Conc_Conversion import mole_to_mass_fraction


def find_liquid_concentration(P_MPa, T_K):
    """Invert the Patek-Klomfar bubble-point function for liquid NH3 x."""
    def residual(x):
        return bubble_point_temperature(P_MPa, x) - T_K

    x_lo, x_hi = 1.0e-8, 1.0 - 1.0e-8
    f_lo, f_hi = residual(x_lo), residual(x_hi)
    if f_lo == 0.0:
        return x_lo
    if f_hi == 0.0:
        return x_hi
    if f_lo * f_hi > 0.0:
        raise ValueError(
            f"Bubble-point inversion is not bracketed at P={P_MPa:.6f} MPa, "
            f"T={T_K:.3f} K. Endpoint residuals: {f_lo:.3f}, {f_hi:.3f} K."
        )
    return brentq(residual, x_lo, x_hi, xtol=1e-12)


def get_cycle_data(
    T_evap_C=-10.0,
    T_cond_C=35.0,
    T_abs_C=30.0,
    T_gen_C=140.0,
    m_ref=1.0
):
    """Calculate cycle pressures and solution concentrations from inputs."""
    if m_ref <= 0:
        raise ValueError("Refrigerant mass flow rate must be positive.")

    T_evap = T_evap_C + 273.15
    T_cond = T_cond_C + 273.15
    T_abs = T_abs_C + 273.15
    T_gen = T_gen_C + 273.15

    P_low_Pa = PropsSI("P", "T", T_evap, "Q", 1, "Ammonia")
    P_high_Pa = PropsSI("P", "T", T_cond, "Q", 0, "Ammonia")
    P_low = P_low_Pa / 1.0e6
    P_high = P_high_Pa / 1.0e6

    if not 0.0 < P_low <= 2.0 or not 0.0 < P_high <= 2.0:
        raise ValueError(
            "The resulting cycle pressures must lie within the "
            "Patek-Klomfar correlation limit of 0–2 MPa."
        )

    x_strong = find_liquid_concentration(P_low, T_abs)
    x_weak = find_liquid_concentration(P_high, T_gen)
    w_strong = mole_to_mass_fraction(x_strong)
    w_weak = mole_to_mass_fraction(x_weak)

    if not (0.0 <= w_weak < w_strong <= 1.0):
        raise ValueError("Strong solution must be richer in NH3 than weak solution.")

    return {
        "T_evap_C": T_evap_C, "T_cond_C": T_cond_C,
        "T_abs_C": T_abs_C, "T_gen_C": T_gen_C,
        "T_evap": T_evap, "T_cond": T_cond,
        "T_abs": T_abs, "T_gen": T_gen,
        "P_low_Pa": P_low_Pa, "P_high_Pa": P_high_Pa,
        "P_low": P_low, "P_high": P_high,
        "m_ref": m_ref,
        "x_strong": x_strong, "x_weak": x_weak,
        "w_strong": w_strong, "w_weak": w_weak
    }


if __name__ == "__main__":
    d = get_cycle_data()
    print("=" * 75)
    print("NH3-H2O SINGLE-EFFECT ABSORPTION REFRIGERATION SYSTEM")
    print("OPERATING CONDITIONS AND SOLUTION CONCENTRATIONS")
    print("=" * 75)
    print(f"Evaporator temperature : {d['T_evap_C']:.2f} °C")
    print(f"Condenser temperature  : {d['T_cond_C']:.2f} °C")
    print(f"Absorber temperature   : {d['T_abs_C']:.2f} °C")
    print(f"Generator temperature  : {d['T_gen_C']:.2f} °C")
    print(f"\nHigh-side pressure : {d['P_high']:.8f} MPa")
    print(f"Low-side pressure  : {d['P_low']:.8f} MPa")
    print(f"\nStrong solution x : {d['x_strong']:.8f}")
    print(f"Strong solution w : {d['w_strong']:.8f}")
    print(f"Weak solution x   : {d['x_weak']:.8f}")
    print(f"Weak solution w   : {d['w_weak']:.8f}")
    print(f"\nDelta x : {d['x_strong']-d['x_weak']:.8f}")

    print("\nGenerator-temperature sensitivity")
    print(f"{'Tgen (°C)':>12}{'Weak x':>15}{'Delta x':>15}")
    for Tc in [120.0, 130.0, 140.0, 150.0, 160.0]:
        xw = find_liquid_concentration(d["P_high"], Tc + 273.15)
        print(f"{Tc:12.2f}{xw:15.6f}{d['x_strong']-xw:15.6f}")
