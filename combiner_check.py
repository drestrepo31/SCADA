"""
combiner_check.py - Check string currents in a 16-string combiner box.

Flags open strings (about 0 A) and underperforming strings
(below 80 % of the mean of the working strings).

Usage: python3 combiner_check.py
"""

# ---------- Constants ----------
UNDERPERFORM_RATIO = 0.80   # below 80 % of the mean = underperforming
OPEN_LIMIT_A = 0.1          # below this = open string
CURRENTS_A = [11.8, 11.9, 12.0, 11.7, 9.1, 11.8, 0.0, 12.1,
              11.9, 11.6, 11.8, 8.9, 12.0, 11.9, 11.7, 11.8]


# ---------- Calculation functions ----------
def find_open_strings(currents):
    """Return a list of string numbers (starting at 1) below OPEN_LIMIT_A."""
    open_strings = []
    for number, current in enumerate(currents, start=1):
        if current < OPEN_LIMIT_A:
            open_strings.append(number)
    return open_strings


def underperform_threshold(mean):
    """Return the current threshold for underperforming strings."""
    return UNDERPERFORM_RATIO * mean


def mean_of_working(currents):
    """Return the mean current of the strings that are not open."""
    working_currents = [current for current in currents if current >= OPEN_LIMIT_A]
    if not working_currents:
        raise ValueError("all strings are open")
    return sum(working_currents) / len(working_currents)


def find_underperforming(currents, mean):
    """Return a list of (string_number, current, percent_of_mean)
    for working strings below UNDERPERFORM_RATIO * mean."""
    weak = []
    threshold = underperform_threshold(mean)
    for number, current in enumerate(currents, start=1):
        if OPEN_LIMIT_A <= current < threshold:
            weak.append((number, current, current / mean * 100))
    return weak


# ---------- Main ----------
def main():
    print("=== Combiner box check ===")

    for number, current in enumerate(CURRENTS_A, start=1):
        print(f"String {number:2d}: {current:5.2f} A")
    try:
        mean = mean_of_working(CURRENTS_A)
    except ValueError as error:
        print(error)
        return
    threshold = underperform_threshold(mean)
    print(f"Mean of working strings: {mean:.2f} A")
    print(f"Threshold: {threshold:.2f} A")
    open_strings = find_open_strings(CURRENTS_A)
    weak_strings = find_underperforming(CURRENTS_A, mean)
    for string_num in open_strings:
        print(f"String {string_num:2d}: OPEN (check fuse / connector)")
    for string_num, current, percent in weak_strings:
        print(
            f"String {string_num:2d}: {current:.2f} A "
            f"({percent:.1f} % of mean) UNDERPERFORMING"
        )
    if not open_strings and not weak_strings:
        print("All strings OK")


# ---------- Entry point ----------
if __name__ == "__main__":
    main()