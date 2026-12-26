"""
string_sizing.py - Valid PV string length for an inverter.

Maximum modules per string: Voc at the coldest site temperature must stay
below the inverter's maximum DC voltage. At dawn the cells are at about
ambient temperature, so the minimum ambient temperature is used.

Minimum modules per string: Vmp at the hottest cell temperature must stay
above the inverter's minimum MPPT voltage. In full sun the cells run much
hotter than the air, so the cell temperature is estimated with the NOCT model.

Run: python3 string_sizing.py
"""

import math

STC_TEMP_C = 25.0            # Standard Test Conditions cell temperature [°C]
NOCT_AMBIENT_C = 20.0        # ambient temperature at NOCT conditions [°C]
NOCT_IRRADIANCE_W_M2 = 800.0 # irradiance at NOCT conditions [W/m²]
DESIGN_IRRADIANCE_W_M2 = 1000.0


def read_float(prompt):
    """Ask until the user types a valid number."""
    while True:
        try:
            return float(input(prompt))
        except ValueError:
            print("  Not a valid number, try again (use a dot for decimals).")


def cell_temperature(t_ambient_c, noct_c, irradiance_w_m2=DESIGN_IRRADIANCE_W_M2):
    """Return the cell temperature [°C] using the NOCT model."""
    return t_ambient_c + (noct_c - NOCT_AMBIENT_C) / NOCT_IRRADIANCE_W_M2 * irradiance_w_m2


def max_modules_per_string(voc_v, coef_voc_pct, t_min_c, v_max_dc_v):
    """Return (Voc at t_min_c [V], maximum modules per string)."""
    voc_cold_v = voc_v * (1 + (coef_voc_pct / 100) * (t_min_c - STC_TEMP_C))
    max_modules = int(v_max_dc_v // voc_cold_v)  # round down: never exceed the limit
    return voc_cold_v, max_modules


def min_modules_per_string(vmp_v, coef_pmax_pct, t_cell_max_c, v_mppt_min_v):
    """Return (Vmp at t_cell_max_c [V], minimum modules per string).

    Datasheets give no Vmp coefficient, so the Pmax coefficient is used instead.
    """
    vmp_hot_v = vmp_v * (1 + (coef_pmax_pct / 100) * (t_cell_max_c - STC_TEMP_C))
    min_modules = math.ceil(v_mppt_min_v / vmp_hot_v)  # round up: stay above MPPT min
    return vmp_hot_v, min_modules


def main():
    # --- Inputs: module datasheet ---
    voc_v = read_float("Module Voc at STC [V]: ")
    vmp_v = read_float("Module Vmp at STC [V]: ")
    coef_voc_pct = read_float("Voc temperature coefficient [%/°C]: ")
    coef_pmax_pct = read_float("Pmax temperature coefficient [%/°C] (used for Vmp): ")
    noct_c = read_float("Module NOCT [°C]: ")

    # --- Inputs: site ---
    t_min_c = read_float("Minimum ambient temperature [°C]: ")
    t_amb_max_c = read_float("Maximum ambient temperature [°C]: ")

    # --- Inputs: inverter ---
    v_max_dc_v = read_float("Inverter max DC voltage [V]: ")
    v_mppt_min_v = read_float("Inverter minimum MPPT voltage [V]: ")

    # --- Input checks ---
    if voc_v <= 0 or vmp_v <= 0 or v_max_dc_v <= 0 or v_mppt_min_v <= 0:
        print("  Voltages must be positive.")
        return
    if vmp_v >= voc_v:
        print("  Vmp must be lower than Voc.")
        return
    if coef_voc_pct >= 0 or coef_pmax_pct >= 0:
        print("  Temperature coefficients must be negative (for example -0.27).")
        return
    if noct_c <= NOCT_AMBIENT_C:
        print("  NOCT must be above 20 °C (typical 42 to 46 °C).")
        return

    # --- Calculations ---
    t_cell_max_c = cell_temperature(t_amb_max_c, noct_c)
    voc_cold_v, max_modules = max_modules_per_string(voc_v, coef_voc_pct, t_min_c, v_max_dc_v)
    vmp_hot_v, min_modules = min_modules_per_string(vmp_v, coef_pmax_pct, t_cell_max_c, v_mppt_min_v)

    # --- Results ---
    print(f"Cell temperature at {t_amb_max_c:.1f} °C ambient: {t_cell_max_c:.1f} °C")
    print(f"Voc at {t_min_c:.1f} °C: {voc_cold_v:.2f} V")
    print(f"Vmp at {t_cell_max_c:.1f} °C: {vmp_hot_v:.2f} V")
    print(f"String Voc at {max_modules} modules: {max_modules * voc_cold_v:.1f} V")
    print(f"String Vmp at {min_modules} modules: {min_modules * vmp_hot_v:.1f} V")

    if min_modules > max_modules:
        print("  WARNING: no valid string length. Module and inverter do not match.")
    else:
        print(f"Valid string length: {min_modules} to {max_modules} modules")


if __name__ == "__main__":
    main()
