import streamlit as st
import pandas as pd
import plotly.express as px

from Pure_Fluids import ammonia, water
from Conc_Conversion import mass_to_mole_fraction, mole_to_mass_fraction
from Temp_Correlations import bubble_point_temperature, dew_point_temperature
from VLE_Composition import vapour_composition, vapour_mass_fraction
from Mixture_Enthalpy_Calculation import liquid_enthalpy, vapour_enthalpy
from Cycle import get_cycle_data, find_liquid_concentration
from Mass_Balance import calculate_mass_balance
from Thermodynamic_Enthalpies import calculate_state_points
from Energies_COP import calculate_cycle_performance


st.set_page_config(
    page_title="NH3-H2O Absorption Refrigeration System",
    page_icon="❄️",
    layout="wide"
)

st.title("NH₃–H₂O Absorption Refrigeration System")
st.caption("Single-effect absorption refrigeration cycle | Thermodynamic simulation")

with st.sidebar:
    st.header("Navigation")
    page = st.radio(
        "Select module",
        [
            "Dashboard",
            "Property Analysis",
            "Cycle Simulation",
            "Mass Balance",
            "Energy Analysis",
            "Performance Analysis",
            "Parametric Study"
        ]
    )

    st.divider()
    st.header("Operating Conditions")
    with st.form("operating_conditions"):
        Te = st.number_input("Evaporator temperature (°C)", value=-10.0, step=1.0)
        Tc = st.number_input("Condenser temperature (°C)", value=35.0, step=1.0)
        Ta = st.number_input("Absorber temperature (°C)", value=30.0, step=1.0)
        Tg = st.number_input("Generator temperature (°C)", value=140.0, step=1.0)
        mr = st.number_input("Refrigerant flow rate (kg/s)", min_value=0.01, value=1.0, step=0.1)
        eps = st.slider("SHX effectiveness", min_value=0.05, max_value=1.0, value=0.70, step=0.05)
        rho = st.number_input("Solution density (kg/m³)", min_value=100.0, value=950.0, step=10.0)
        submitted = st.form_submit_button("Run simulation", type="primary", use_container_width=True)

    if submitted:
        inputs = {
            "T_evap_C": Te,
            "T_cond_C": Tc,
            "T_abs_C": Ta,
            "T_gen_C": Tg,
            "m_ref": mr
        }
        try:
            cycle = get_cycle_data(**inputs)
            results = calculate_cycle_performance(
                cycle_data=cycle,
                rho_solution=rho,
                shx_effectiveness=eps
            )
            st.session_state["rac_inputs"] = {
                **inputs, "rho_solution": rho, "shx_effectiveness": eps
            }
            st.session_state["rac_results"] = results
            st.session_state["rac_error"] = None
        except Exception as exc:
            st.session_state["rac_error"] = str(exc)
            st.session_state.pop("rac_results", None)

    st.caption("Run the simulation after changing any operating input.")

inputs = st.session_state.get("rac_inputs", {
    "T_evap_C": -10.0, "T_cond_C": 35.0, "T_abs_C": 30.0,
    "T_gen_C": 140.0, "m_ref": 1.0,
    "rho_solution": 950.0, "shx_effectiveness": 0.70
})
d = st.session_state.get("rac_results")

if st.session_state.get("rac_error"):
    st.error(f"Simulation could not be completed: {st.session_state['rac_error']}")

def show_no_results():
    st.info("Set the operating conditions in the sidebar and click **Run simulation**.")

def state_point_table(data):
    rows = [
        (1, "Condenser outlet – NH₃ liquid", data["T_cond_C"], data["h1"]),
        (2, "Refrigerant throttling valve outlet", None, data["h2"]),
        (3, "Evaporator outlet – NH₃ vapour", data["T_evap_C"], data["h3"]),
        (4, "Absorber outlet – strong solution", data["T_abs_C"], data["h4"]),
        (5, "Solution pump outlet", data["T5"] - 273.15, data["h5"]),
        (6, "Strong solution after SHX", data["T6"] - 273.15, data["h6"]),
        (7, "Generator outlet – weak solution", data["T_gen_C"], data["h7"]),
        (8, "Weak solution after SHX", data["T8"] - 273.15, data["h8"]),
        (9, "Weak solution throttling valve outlet", None, data["h9"]),
        (10, "Generator outlet – pure NH₃ gas", data["T_gen_C"], data["h10"])
    ]
    return pd.DataFrame([
        {
            "State": i,
            "Description": desc,
            "Temperature (°C)": None if temp is None else round(temp, 3),
            "Enthalpy (kJ/kg)": round(h, 4)
        }
        for i, desc, temp, h in rows
    ])

if page == "Dashboard":
    st.subheader("Cycle dashboard")
    if d is None:
        show_no_results()
    else:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Thermal COP", f"{d['COP_thermal']:.4f}")
        c2.metric("Overall COP", f"{d['COP_overall']:.4f}")
        c3.metric("Cooling capacity", f"{d['Q_evaporator']:.2f} kW")
        c4.metric("Generator heat input", f"{d['Q_generator']:.2f} kW")

        st.divider()
        st.subheader("Operating conditions and cycle pressures")
        summary = pd.DataFrame({
            "Parameter": [
                "Evaporator temperature", "Condenser temperature",
                "Absorber temperature", "Generator temperature",
                "Low-side pressure", "High-side pressure",
                "Refrigerant flow rate", "SHX effectiveness"
            ],
            "Value": [
                f"{d['T_evap_C']:.2f} °C", f"{d['T_cond_C']:.2f} °C",
                f"{d['T_abs_C']:.2f} °C", f"{d['T_gen_C']:.2f} °C",
                f"{d['P_low']:.6f} MPa", f"{d['P_high']:.6f} MPa",
                f"{d['m_ref']:.3f} kg/s", f"{d['epsilon_SHX']:.2f}"
            ]
        })
        st.dataframe(summary, use_container_width=True, hide_index=True)
        st.subheader("Solution concentrations")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Strong solution x", f"{d['x_strong']:.5f}")
        c2.metric("Weak solution x", f"{d['x_weak']:.5f}")
        c3.metric("Strong solution w", f"{d['w_strong']:.5f}")
        c4.metric("Weak solution w", f"{d['w_weak']:.5f}")

elif page == "Property Analysis":
    st.subheader("Thermodynamic property tools")
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Pure fluids", "Concentration", "Bubble / dew",
        "VLE", "Mixture enthalpy"
    ])

    with tab1:
        fluid_name = st.selectbox("Fluid", ["Ammonia", "Water"])
        T_C = st.number_input("Temperature (°C)", value=30.0, key="pure_T")
        P_kPa = st.number_input("Pressure (kPa)", value=101.325, min_value=0.1, key="pure_P")
        if st.button("Calculate pure-fluid properties"):
            fluid = ammonia if fluid_name == "Ammonia" else water
            T_K, P_Pa = T_C + 273.15, P_kPa * 1000.0
            try:
                props = {
                    "Saturation pressure (kPa)": fluid.saturation_pressure(T_K) / 1000,
                    "Saturation temperature (°C)": fluid.saturation_temperature(P_Pa) - 273.15,
                    "Enthalpy (kJ/kg)": fluid.enthalpy(T_K, P_Pa) / 1000,
                    "Density (kg/m³)": fluid.density(T_K, P_Pa),
                    "Specific heat (kJ/kg·K)": fluid.specific_heat(T_K, P_Pa) / 1000
                }
                hf, hg = fluid.saturation_enthalpies(P_Pa)
                props["Saturated liquid enthalpy (kJ/kg)"] = hf / 1000
                props["Saturated vapour enthalpy (kJ/kg)"] = hg / 1000
                st.dataframe(pd.DataFrame(props.items(), columns=["Property", "Value"]),
                             use_container_width=True, hide_index=True)
            except Exception as exc:
                st.error(f"CoolProp could not evaluate this state: {exc}")

    with tab2:
        direction = st.radio("Conversion", ["Mass fraction → mole fraction",
                                            "Mole fraction → mass fraction"], horizontal=True)
        fraction = st.number_input("Ammonia fraction", min_value=0.0, max_value=1.0,
                                   value=0.30, step=0.01, key="conc_fraction")
        if direction.startswith("Mass"):
            converted = mass_to_mole_fraction(fraction)
            st.metric("Ammonia mole fraction", f"{converted:.8f}")
        else:
            converted = mole_to_mass_fraction(fraction)
            st.metric("Ammonia mass fraction", f"{converted:.8f}")

    with tab3:
        kind = st.radio("Temperature correlation", ["Bubble point", "Dew point"], horizontal=True)
        p_corr = st.number_input("Correlation pressure (MPa)", min_value=0.001,
                                 max_value=2.0, value=1.0, step=0.05)
        z = st.number_input("Liquid x / Vapour y", min_value=0.0, max_value=1.0,
                            value=0.5, step=0.01)
        if st.button("Calculate equilibrium temperature"):
            try:
                temp = (bubble_point_temperature(p_corr, z) if kind == "Bubble point"
                        else dew_point_temperature(p_corr, z))
                st.metric(f"{kind} temperature", f"{temp:.3f} K",
                          f"{temp - 273.15:.3f} °C")
            except Exception as exc:
                st.error(str(exc))

    with tab4:
        p_vle = st.number_input("VLE pressure (MPa)", min_value=0.001,
                                max_value=2.0, value=1.0, step=0.05)
        x_vle = st.number_input("Liquid ammonia mole fraction x", min_value=0.0,
                                max_value=0.999, value=0.20, step=0.01)
        if st.button("Calculate VLE composition"):
            try:
                y_vle = vapour_composition(p_vle, x_vle)
                st.dataframe(pd.DataFrame({
                    "Phase": ["Liquid", "Vapour"],
                    "NH₃ mole fraction": [x_vle, y_vle],
                    "NH₃ mass fraction": [mole_to_mass_fraction(x_vle),
                                         vapour_mass_fraction(y_vle)]
                }), use_container_width=True, hide_index=True)
            except Exception as exc:
                st.error(str(exc))
        st.caption("The published correlation is displayed as implemented; its independent accuracy is not implied.")

    with tab5:
        phase = st.radio("Mixture phase", ["Liquid", "Vapour"], horizontal=True)
        T_mix_C = st.number_input("Mixture temperature (°C)", value=60.0, key="mix_T")
        z_mix = st.number_input("Ammonia mole fraction", min_value=0.0, max_value=1.0,
                                value=0.30, step=0.01, key="mix_z")
        if st.button("Calculate mixture enthalpy"):
            try:
                hmix = (liquid_enthalpy(T_mix_C + 273.15, z_mix) if phase == "Liquid"
                        else vapour_enthalpy(T_mix_C + 273.15, z_mix))
                st.metric(f"{phase} mixture enthalpy", f"{hmix:.4f} kJ/kg")
            except Exception as exc:
                st.error(str(exc))

elif page == "Cycle Simulation":
    st.subheader("Cycle state points")
    if d is None:
        show_no_results()
    else:
        st.write(f"High-side pressure: **{d['P_high']:.6f} MPa**  |  "
                 f"Low-side pressure: **{d['P_low']:.6f} MPa**")
        st.dataframe(state_point_table(d), use_container_width=True, hide_index=True)
        st.caption("Temperatures after throttling are not solved by the current model and are shown as N/A.")

elif page == "Mass Balance":
    st.subheader("Mass balance")
    if d is None:
        show_no_results()
    else:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Refrigerant flow", f"{d['m_ref']:.5f} kg/s")
        c2.metric("Strong solution flow", f"{d['m_strong']:.5f} kg/s")
        c3.metric("Weak solution flow", f"{d['m_weak']:.5f} kg/s")
        c4.metric("Circulation ratio", f"{d['circulation_ratio']:.5f}")
        mass_df = pd.DataFrame({
            "Balance": ["Total mass", "Ammonia", "Water"],
            "Absolute error (kg/s)": [
                d["mass_balance_errors"]["total"],
                d["mass_balance_errors"]["ammonia"],
                d["mass_balance_errors"]["water"]
            ]
        })
        st.dataframe(mass_df, use_container_width=True, hide_index=True)
        if max(d["mass_balance_errors"].values()) <= 1e-9:
            st.success("Mass conservation check passed at the specified numerical tolerance.")

elif page == "Energy Analysis":
    st.subheader("Component energy duties")
    if d is None:
        show_no_results()
    else:
        energy_df = pd.DataFrame({
            "Component": ["Generator heat input", "Condenser heat rejection",
                          "Evaporator cooling", "Absorber heat rejection",
                          "Solution pump work"],
            "Duty (kW)": [d["Q_generator"], d["Q_condenser"],
                          d["Q_evaporator"], d["Q_absorber"], d["W_pump"]]
        })
        st.dataframe(energy_df, use_container_width=True, hide_index=True)
        fig = px.bar(energy_df, x="Component", y="Duty (kW)",
                     title="Component duties and pump work")
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Solution heat exchanger")
        c1, c2, c3 = st.columns(3)
        c1.metric("Maximum SHX duty", f"{d['Q_SHX_max']:.2f} kW")
        c2.metric("Actual SHX duty", f"{d['Q_SHX']:.2f} kW")
        c3.metric("Effectiveness", f"{d['epsilon_SHX']:.2f}")
        shx_df = pd.DataFrame({
            "Parameter": ["Strong solution outlet temperature",
                          "Weak solution outlet temperature",
                          "Heat gained by strong solution",
                          "Heat lost by weak solution",
                          "Hot-end approach", "Cold-end approach",
                          "SHX energy error"],
            "Value": [
                f"{d['T6']-273.15:.3f} °C", f"{d['T8']-273.15:.3f} °C",
                f"{d['Q_SHX_cold']:.6f} kW", f"{d['Q_SHX_hot']:.6f} kW",
                f"{d['DT_hot_end']:.3f} K", f"{d['DT_cold_end']:.3f} K",
                f"{d['SHX_error']:.3e} kW"
            ]
        })
        st.dataframe(shx_df, use_container_width=True, hide_index=True)
        st.caption("The SHX is represented by the existing enthalpy-effectiveness approximation.")

elif page == "Performance Analysis":
    st.subheader("Cycle performance")
    if d is None:
        show_no_results()
    else:
        c1, c2, c3 = st.columns(3)
        c1.metric("Thermal COP", f"{d['COP_thermal']:.5f}")
        c2.metric("Overall COP", f"{d['COP_overall']:.5f}")
        c3.metric("Cooling capacity", f"{d['Q_evaporator']:.3f} kW")
        st.subheader("Overall energy balance")
        c1, c2, c3 = st.columns(3)
        c1.metric("Energy input", f"{d['energy_input']:.4f} kW")
        c2.metric("Energy output", f"{d['energy_output']:.4f} kW")
        c3.metric("Relative energy error", f"{d['relative_energy_error']:.3e} %")
        st.warning(
            "Energy closure is calculated from the component balances in this model. "
            "It is an internal consistency check, not independent validation of the "
            "property correlations or the complete physical cycle."
        )

elif page == "Parametric Study":
    st.subheader("Parametric study")
    if d is None:
        show_no_results()
    else:
        variable = st.selectbox("Vary parameter", [
            "Generator temperature (°C)", "Evaporator temperature (°C)",
            "Condenser temperature (°C)", "Absorber temperature (°C)",
            "SHX effectiveness"
        ])
        if variable == "Generator temperature (°C)":
            values = list(range(120, 161, 5))
            key, unit = "T_gen_C", "°C"
        elif variable == "Evaporator temperature (°C)":
            values = list(range(-20, 1, 2))
            key, unit = "T_evap_C", "°C"
        elif variable == "Condenser temperature (°C)":
            values = list(range(30, 51, 2))
            key, unit = "T_cond_C", "°C"
        elif variable == "Absorber temperature (°C)":
            values = list(range(25, 41, 2))
            key, unit = "T_abs_C", "°C"
        else:
            values = [round(v, 2) for v in [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]]
            key, unit = "shx_effectiveness", ""

        if st.button("Run parametric study"):
            records = []
            base = dict(inputs)
            for value in values:
                case = dict(base)
                case[key] = value
                try:
                    cycle_case = get_cycle_data(
                        T_evap_C=case["T_evap_C"],
                        T_cond_C=case["T_cond_C"],
                        T_abs_C=case["T_abs_C"],
                        T_gen_C=case["T_gen_C"],
                        m_ref=case["m_ref"]
                    )
                    result = calculate_cycle_performance(
                        cycle_data=cycle_case,
                        rho_solution=case["rho_solution"],
                        shx_effectiveness=case.get("shx_effectiveness", inputs["shx_effectiveness"])
                    )
                    records.append({
                        "Parameter value": value,
                        "Thermal COP": result["COP_thermal"],
                        "Overall COP": result["COP_overall"],
                        "Cooling capacity (kW)": result["Q_evaporator"]
                    })
                except Exception:
                    records.append({
                        "Parameter value": value,
                        "Thermal COP": None,
                        "Overall COP": None,
                        "Cooling capacity (kW)": None
                    })
            param_df = pd.DataFrame(records)
            st.session_state["parametric_results"] = param_df

        if "parametric_results" in st.session_state:
            param_df = st.session_state["parametric_results"]
            st.dataframe(param_df, use_container_width=True, hide_index=True)
            valid = param_df.dropna(subset=["Thermal COP"])
            if not valid.empty:
                fig = px.line(valid, x="Parameter value",
                              y=["Thermal COP", "Overall COP"],
                              markers=True, title=f"COP sensitivity to {variable}")
                st.plotly_chart(fig, use_container_width=True)

st.divider()
st.caption(
    "Model basis: Pátek–Klomfar (1995) NH₃–H₂O correlations and CoolProp pure-ammonia "
    "properties. Results remain subject to the stated modelling assumptions and "
    "independent thermodynamic validation."
)
