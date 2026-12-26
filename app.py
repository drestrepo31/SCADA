"""
app.py - Web interface for PV string sizing.
Run locally: streamlit run app.py
"""

import streamlit as st

from string_sizing import (
    cell_temperature,
    max_modules_per_string,
    min_modules_per_string,
)

st.title("PV string sizing")
st.write("Valid modules per string for a module and inverter pair.")

col_module, col_site, col_inverter = st.columns(3)
with col_module:
    st.subheader("Module")
    voc_v = st.number_input("Voc at STC [V]", value=49.5)
    vmp_v = st.number_input("Vmp at STC [V]", value=41.6)
    coef_voc_pct = st.number_input("Voc temp. coefficient [%/°C]", value=-0.27)
    coef_pmax_pct = st.number_input("Pmax temp. coefficient [%/°C]", value=-0.30)
    noct_c = st.number_input("NOCT [°C]", value=45.0)
with col_site:
    st.subheader("Site")
    t_min_c = st.number_input("Minimum ambient [°C]", value=5.0)
    t_amb_max_c = st.number_input("Maximum ambient [°C]", value=40.0)
with col_inverter:
    st.subheader("Inverter")
    v_max_dc_v = st.number_input("Max DC voltage [V]", value=1500.0)
    v_mppt_min_v = st.number_input("Min MPPT voltage [V]", value=860.0)

if min(voc_v, vmp_v, v_max_dc_v, v_mppt_min_v) <= 0:
    st.error("Voltages must be positive.")
elif vmp_v >= voc_v:
    st.error("Vmp must be lower than Voc.")
elif coef_voc_pct >= 0 or coef_pmax_pct >= 0:
    st.error("Temperature coefficients must be negative.")
elif noct_c <= 20:
    st.error("NOCT must be above 20 °C (typical 42 to 46 °C).")
else:
    t_cell_max_c = cell_temperature(t_amb_max_c, noct_c)
    voc_cold_v, max_modules = max_modules_per_string(voc_v, coef_voc_pct, t_min_c, v_max_dc_v)
    vmp_hot_v, min_modules = min_modules_per_string(vmp_v, coef_pmax_pct, t_cell_max_c, v_mppt_min_v)

    c1, c2, c3 = st.columns(3)
    c1.metric("Max cell temperature", f"{t_cell_max_c:.1f} °C")
    c2.metric("Voc at min ambient", f"{voc_cold_v:.2f} V")
    c3.metric("Vmp at max cell temp.", f"{vmp_hot_v:.2f} V")

    if min_modules > max_modules:
        st.error("No valid string length: module and inverter do not match.")
    else:
        st.success(f"Valid string length: {min_modules} to {max_modules} modules")
        st.caption(
            f"String Voc at {max_modules} modules: {max_modules * voc_cold_v:.1f} V · "
            f"String Vmp at {min_modules} modules: {min_modules * vmp_hot_v:.1f} V"
        )