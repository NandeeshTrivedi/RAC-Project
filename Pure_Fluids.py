import CoolProp.CoolProp as CP


class PureFluid:
    """Pure-fluid properties from CoolProp. T [K], P [Pa], h [J/kg]."""

    def __init__(self, fluid):
        self.fluid = fluid

    def saturation_pressure(self, T):
        return CP.PropsSI("P", "T", T, "Q", 0, self.fluid)

    def saturation_temperature(self, P):
        return CP.PropsSI("T", "P", P, "Q", 0, self.fluid)

    def enthalpy(self, T, P):
        return CP.PropsSI("Hmass", "T", T, "P", P, self.fluid)

    def density(self, T, P):
        return CP.PropsSI("Dmass", "T", T, "P", P, self.fluid)

    def specific_heat(self, T, P):
        return CP.PropsSI("Cpmass", "T", T, "P", P, self.fluid)

    def saturation_enthalpies(self, P):
        h_liquid = CP.PropsSI("Hmass", "P", P, "Q", 0, self.fluid)
        h_vapour = CP.PropsSI("Hmass", "P", P, "Q", 1, self.fluid)
        return h_liquid, h_vapour


ammonia = PureFluid("Ammonia")
water = PureFluid("Water")


def display_properties(fluid, name, T, P):
    print("\n" + "=" * 55)
    print(f"PROPERTIES OF {name}")
    print("=" * 55)
    print(f"Temperature        : {T:.2f} K")
    print(f"Pressure           : {P / 1000:.3f} kPa")
    print(f"Saturation pressure: {fluid.saturation_pressure(T) / 1000:.3f} kPa")
    print(f"Saturation temp.   : {fluid.saturation_temperature(P):.2f} K")
    print(f"Enthalpy           : {fluid.enthalpy(T, P) / 1000:.3f} kJ/kg")
    print(f"Density            : {fluid.density(T, P):.3f} kg/m3")
    print(f"Specific heat      : {fluid.specific_heat(T, P) / 1000:.4f} kJ/kg-K")
    h_f, h_g = fluid.saturation_enthalpies(P)
    print(f"Saturated liquid h : {h_f / 1000:.3f} kJ/kg")
    print(f"Saturated vapour h : {h_g / 1000:.3f} kJ/kg")


if __name__ == "__main__":
    T_test = 303.15
    P_test = 101325.0
    display_properties(ammonia, "AMMONIA (NH3)", T_test, P_test)
    display_properties(water, "WATER (H2O)", T_test, P_test)
