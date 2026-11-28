import numpy as np

# Patek and Klomfar (1995), Tables 4 and 5.
liquid_enthalpy_coefficients = np.array([
    [0, 1, -0.761080e1], [0, 4, 0.256905e2],
    [0, 8, -0.247092e3], [0, 9, 0.325952e3],
    [0, 12, -0.158854e3], [0, 14, 0.619084e2],
    [1, 0, 0.114314e2], [1, 1, 0.118157e1],
    [2, 1, 0.284179e1], [3, 3, 0.741609e1],
    [5, 3, 0.891844e3], [5, 4, -0.161309e4],
    [5, 5, 0.622106e3], [6, 2, -0.207588e3],
    [6, 4, -0.687393e1], [8, 0, 0.350716e1]
], dtype=float)

vapour_enthalpy_coefficients = np.array([
    [0, 0, 0.128827e1], [1, 0, 0.125247e0],
    [2, 0, -0.208748e1], [3, 0, 0.217696e1],
    [0, 2, 0.235687e1], [1, 2, -0.886987e1],
    [2, 2, 0.102635e2], [3, 2, -0.237440e1],
    [0, 3, -0.670515e1], [1, 3, 0.164508e2],
    [2, 3, -0.936849e1], [0, 4, 0.842254e1],
    [1, 4, -0.858807e1], [0, 5, -0.277049e1],
    [4, 6, -0.961248e0], [2, 7, 0.988009e0],
    [3, 10, 0.308482e0]
], dtype=float)


def liquid_enthalpy(T, x):
    """Patek-Klomfar liquid-solution enthalpy [kJ/kg]."""
    if T <= 0.0:
        raise ValueError("Temperature must be positive.")
    if not 0.0 <= x <= 1.0:
        raise ValueError("Liquid mole fraction must lie between 0 and 1.")
    T0, h0 = 273.16, 100.0
    total = sum(
        a * (T / T0 - 1.0)**int(m) * x**int(n)
        for m, n, a in liquid_enthalpy_coefficients
    )
    return float(h0 * total)


def vapour_enthalpy(T, y):
    """Patek-Klomfar saturated-mixture vapour enthalpy [kJ/kg]."""
    if T <= 0.0:
        raise ValueError("Temperature must be positive.")
    if not 0.0 <= y <= 1.0:
        raise ValueError("Vapour mole fraction must lie between 0 and 1.")
    T0, h0 = 324.0, 1000.0
    total = sum(
        a * (1.0 - T / T0)**int(m) * (1.0 - y)**(int(n) / 4.0)
        for m, n, a in vapour_enthalpy_coefficients
    )
    return float(h0 * total)


if __name__ == "__main__":
    liquid_cases = [(303.15, 0.10), (303.15, 0.30),
                    (333.15, 0.50), (393.15, 0.30)]
    vapour_cases = [(373.15, 0.70), (373.15, 0.90),
                    (393.15, 0.90), (423.15, 0.95)]

    print("=" * 75)
    print("NH3-H2O MIXTURE ENTHALPY CORRELATIONS")
    print("=" * 75)
    print("\nLiquid enthalpy")
    for T, x in liquid_cases:
        print(f"T={T:.2f} K, x={x:.3f}, h={liquid_enthalpy(T, x):.4f} kJ/kg")
    print("\nVapour enthalpy (correlation domain only)")
    for T, y in vapour_cases:
        print(f"T={T:.2f} K, y={y:.3f}, h={vapour_enthalpy(T, y):.4f} kJ/kg")
