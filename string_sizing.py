"""
string_sizing.py - Valid PV string length for an inverter.

Maximum modules per string: Voc at the coldest site temperature must stay
below the inverter's maximum DC voltage.
Minimum modules per string: Vmp at the hottest site temperature must stay
above the inverter's minimum MPPT voltage.

Run: python3 string_sizing.py
"""

import math

STC_TEMP_C = 25.0  # Standard Test Conditions site temperature [°C]


def read_float(prompt):
    """Ask until the user types a valid number."""
    while True:
        try:
            return float(input(prompt))
        except ValueError:
            print("  Not a valid number, try again (use a dot for decimals).")


def max_modules_per_string(voc_v, coef_voc_pct, t_min_c, v_max_dc_v):
    """Return (Voc at t_min_c [V], maximum modules per string)."""
    voc_cold_v = voc_v * (1 + (coef_voc_pct / 100) * (t_min_c - STC_TEMP_C))
    max_modules = int(v_max_dc_v // voc_cold_v)  # round down: never exceed the limit
    return voc_cold_v, max_modules


def min_modules_per_string(vmp_v, coef_pmax_pct, t_site_max_c, v_mppt_min_v):
    """Return (Vmp at t_site_max_c [V], minimum modules per string).

    Datasheets give no Vmp coefficient, so the Pmax coefficient is used instead.
    """
    vmp_hot_v = vmp_v * (1 + (coef_pmax_pct / 100) * (t_site_max_c - STC_TEMP_C))
    min_modules = math.ceil(v_mppt_min_v / vmp_hot_v)  # round up: stay above MPPT min
    return vmp_hot_v, min_modules


def main():
    # --- Inputs: cold case ---
    voc_v = read_float("Module Voc at STC [V]: ")
    coef_voc_pct = read_float("Voc temperature coefficient [%/°C]: ")
    t_min_c = read_float("Minimum site temperature [°C]: ")
    v_max_dc_v = read_float("Inverter max DC voltage [V]: ")

    # --- Inputs: hot case ---
    vmp_v = read_float("Module Vmp at STC [V]: ")
    coef_pmax_pct = read_float("Pmax temperature coefficient [%/°C] (used for Vmp): ")
    t_site_max_c = read_float("Maximum site temperature [°C]: ")
    v_mppt_min_v = read_float("Inverter minimum MPPT voltage [V]: ")

    # --- Input checks ---
    if voc_v <= 0 or v_max_dc_v <= 0 or vmp_v <= 0 or v_mppt_min_v <= 0:
        print("  Voltages must be positive.")
        return
    if coef_voc_pct >= 0 or coef_pmax_pct >= 0:
        print("  Temperature coefficients must be negative (for example -0.27).")
        return

    # --- Calculations ---
    voc_cold_v, max_modules = max_modules_per_string(voc_v, coef_voc_pct, t_min_c, v_max_dc_v)
    vmp_hot_v, min_modules = min_modules_per_string(vmp_v, coef_pmax_pct, t_site_max_c, v_mppt_min_v)

    # --- Results ---
    print(f"Voc at {t_min_c:.1f} °C: {voc_cold_v:.2f} V")
    print(f"Vmp at {t_site_max_c:.1f} °C: {vmp_hot_v:.2f} V")
    print(f"String Voc at {max_modules} modules: {max_modules * voc_cold_v:.1f} V")
    print(f"String Vmp at {min_modules} modules: {min_modules * vmp_hot_v:.1f} V")

    if min_modules > max_modules:
        print("  WARNING: no valid string length. Module and inverter do not match.")
    else:
        print(f"Valid string length: {min_modules} to {max_modules} modules")


if __name__ == "__main__":
    main()
