import numpy as np

# Patek and Klomfar (1995), pressure in MPa, temperature in K.
P0 = 2.0
T0 = 100.0

bubble_coefficients = np.array([
    [0, 0,  3.22302], [0, 1, -0.384206], [0, 2, -0.0460965],
    [0, 3, -0.00378945], [0, 4, 0.000135610], [1, 0, 0.487755],
    [1, 1, -0.120108], [1, 2, 0.0106154], [2, 3, 0.000533589],
    [4, 0, 7.85041], [5, 0, -11.5941], [5, 1, -0.0523150],
    [6, 0, 4.89596], [13, 1, 0.0421059]
], dtype=float)

dew_coefficients = np.array([
    [0, 0, 3.24004], [0, 1, -0.395920], [0, 2, 0.0435624],
    [0, 3, -0.00218943], [1, 0, -1.43526], [1, 1, 1.05256],
    [1, 2, -0.0719281], [2, 0, 12.2362], [2, 1, -2.24368],
    [3, 0, -20.1780], [3, 1, 1.10834], [4, 0, 14.5399],
    [4, 2, 0.644312], [5, 0, -2.21246], [5, 2, -0.756266],
    [6, 0, -1.35529], [7, 2, 0.183541]
], dtype=float)


def _validate_inputs(P_MPa, z):
    if not 0.0 < P_MPa <= P0:
        raise ValueError("Correlation pressure must satisfy 0 < P <= 2 MPa.")
    if not 0.0 <= z <= 1.0:
        raise ValueError("Mole fraction must lie between 0 and 1.")


def bubble_point_temperature(P_MPa, x):
    """Bubble-point temperature [K] for liquid NH3 mole fraction x."""
    _validate_inputs(P_MPa, x)
    L = np.log(P0 / P_MPa)
    total = sum(a * (1.0 - x)**int(m) * L**int(n)
                for m, n, a in bubble_coefficients)
    return T0 * total


def dew_point_temperature(P_MPa, y):
    """Dew-point temperature [K] for vapour NH3 mole fraction y."""
    _validate_inputs(P_MPa, y)
    L = np.log(P0 / P_MPa)
    total = sum(b * (1.0 - y)**(int(m) / 4.0) * L**int(n)
                for m, n, b in dew_coefficients)
    return T0 * total


if __name__ == "__main__":
    P_test = 1.0
    print("=" * 65)
    print("NH3-H2O BUBBLE AND DEW POINT TEMPERATURES")
    print("=" * 65)
    for x in [0.3, 0.5, 0.7, 0.9]:
        T = bubble_point_temperature(P_test, x)
        print(f"Bubble: x={x:.3f}, T={T:.3f} K ({T-273.15:.3f} °C)")
    for y in [0.7, 0.8, 0.9, 0.95]:
        T = dew_point_temperature(P_test, y)
        print(f"Dew:    y={y:.3f}, T={T:.3f} K ({T-273.15:.3f} °C)")
