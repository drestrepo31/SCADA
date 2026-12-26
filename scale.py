"""
scale.py - Convert raw analog values into engineering units.

A PLC analog input gives a raw count (Siemens S7: 0 to 27648 for 4-20 mA).
This script scales it to engineering units and flags out-of-range values.

Usage: python3 scale.py
"""

# ---------- Constants ----------
SIEMENS_RAW_MIN = 0
SIEMENS_RAW_MAX = 27648      # 100 % of nominal range
SIEMENS_OVERFLOW = 32767     # overflow / broken wire


# ---------- Helpers ----------
def read_float(prompt):
    """Ask until the user types a valid number."""
    while True:
        try:
            return float(input(prompt))
        except ValueError:
            print("  Not a valid number, try again (use a dot for decimals).")
   
# ---------- Calculation functions ----------
def scale(raw, raw_min, raw_max, eng_min, eng_max):
    """Return the engineering value for a raw reading (straight line)."""
    if raw_max == raw_min:
        raise ValueError("raw_max must differ from raw_min")
    fraction = (raw - raw_min) / (raw_max - raw_min)
    return eng_min + fraction * (eng_max - eng_min)


def is_in_range(raw, raw_min, raw_max):
    """Return True if raw is inside [raw_min, raw_max], otherwise False."""
    return raw_min <= raw <= raw_max


# ---------- Main ----------
def main():
    print("=== Analog scaling ===")

    raw = read_float("Raw value: ")
    raw_min = read_float("Raw minimum: ")
    raw_max = read_float("Raw maximum: ")
    eng_min = read_float("Engineering minimum: ")
    eng_max = read_float("Engineering maximum: ")
    try:
        unit = input("Unit (optional): ").strip()
    except (EOFError, StopIteration):
        unit = ""
    try:
        result = scale(raw, raw_min, raw_max, eng_min, eng_max)
    except ValueError as error:
        print(error)
        return

    unit_suffix = f" {unit}" if unit else ""
    print(f"Scaled value: {result:.2f}{unit_suffix}")

    if not is_in_range(raw, raw_min, raw_max):
        print("WARNING: raw value out of range (overrange or sensor fault)")
        if raw == SIEMENS_OVERFLOW:
            print("OVERFLOW / broken wire")

# ---------- Entry point ----------
if __name__ == "__main__":
    main()