M_NH3 = 17.03026  # kg/kmol
M_H2O = 18.01528  # kg/kmol


def mass_to_mole_fraction(w_NH3):
    if not 0.0 <= w_NH3 <= 1.0:
        raise ValueError("Mass fraction must lie between 0 and 1.")
    n_nh3 = w_NH3 / M_NH3
    n_h2o = (1.0 - w_NH3) / M_H2O
    return n_nh3 / (n_nh3 + n_h2o)


def mole_to_mass_fraction(x_NH3):
    if not 0.0 <= x_NH3 <= 1.0:
        raise ValueError("Mole fraction must lie between 0 and 1.")
    m_nh3 = x_NH3 * M_NH3
    m_h2o = (1.0 - x_NH3) * M_H2O
    return m_nh3 / (m_nh3 + m_h2o)


if __name__ == "__main__":
    test_mass_fractions = [0.1, 0.3, 0.5, 0.7, 0.9]
    print("=" * 60)
    print("NH3-H2O CONCENTRATION CONVERSION")
    print("=" * 60)
    print("\nMass fraction to mole fraction")
    print(f"{'Mass fraction':>18}{'Mole fraction':>18}")
    for w in test_mass_fractions:
        print(f"{w:18.4f}{mass_to_mole_fraction(w):18.4f}")

    print("\nMole fraction to mass fraction")
    print(f"{'Mole fraction':>18}{'Mass fraction':>18}")
    for x in test_mass_fractions:
        print(f"{x:18.4f}{mole_to_mass_fraction(x):18.4f}")

    print("\nRound-trip validation")
    for w in test_mass_fractions:
        recovered = mole_to_mass_fraction(mass_to_mole_fraction(w))
        print(f"Original={w:.6f}, recovered={recovered:.6f}, error={abs(w-recovered):.3e}")
