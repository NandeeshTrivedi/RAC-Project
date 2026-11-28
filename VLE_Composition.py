import numpy as np
from Conc_Conversion import mole_to_mass_fraction

# Patek and Klomfar (1995), Equation (8); pressure in MPa.
P0 = 2.0

vle_coefficients = np.array([
    [0, 0, 1.98022017e1], [0, 1, -1.18092669e1],
    [0, 6, 2.77479980e1], [0, 7, -2.88634277e1],
    [1, 0, -5.91616608e1], [2, 1, 5.78091305e2],
    [2, 2, -6.21736743e0], [3, 2, -3.42198402e3],
    [4, 3, 1.19403127e4], [5, 4, -2.45413777e4],
    [6, 5, 2.91591865e4], [7, 6, -1.84782290e4],
    [7, 7, 2.34819434e3], [8, 7, 4.80310617e3]
], dtype=float)


def vapour_composition(P_MPa, x):
    """Equilibrium vapour NH3 mole fraction y from liquid mole fraction x."""
    if not 0.0 < P_MPa <= P0:
        raise ValueError("Correlation pressure must satisfy 0 < P <= 2 MPa.")
    if not 0.0 <= x < 1.0:
        raise ValueError("Liquid NH3 mole fraction must satisfy 0 <= x < 1.")
    if x == 0.0:
        return 0.0

    total = sum(
        a * (P_MPa / P0)**int(m) * x**(int(n) / 3.0)
        for m, n, a in vle_coefficients
    )
    y = -np.expm1(np.log1p(-x) * total)
    if not np.isfinite(y):
        raise ArithmeticError("VLE correlation returned a non-finite value.")
    return float(y)


def vapour_mass_fraction(y):
    return mole_to_mass_fraction(y)


if __name__ == "__main__":
    P_test = 1.0
    print("=" * 75)
    print("NH3-H2O VAPOUR-LIQUID EQUILIBRIUM")
    print("=" * 75)
    print(f"\nOperating pressure = {P_test:.3f} MPa")
    print(f"{'Liquid x':>12}{'Vapour y':>15}{'Liquid wt.%':>17}{'Vapour wt.%':>17}")
    for x in [0.05, 0.10, 0.20, 0.30]:
        y = vapour_composition(P_test, x)
        print(f"{x:12.4f}{y:15.6f}{100*mole_to_mass_fraction(x):17.4f}"
              f"{100*vapour_mass_fraction(y):17.4f}")

    print("\nPressure sensitivity at x=0.10")
    for P in [0.1, 0.5, 1.0, 1.5, 2.0]:
        print(f"P={P:.3f} MPa, y={vapour_composition(P, 0.10):.6f}")
