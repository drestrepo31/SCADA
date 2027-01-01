"""
alarm_summary.py - Summarize a day of inverter alarm codes.

Counts alarms per code and per severity using dictionaries,
and flags codes that are not in the alarm catalog.

Usage: python3 alarm_summary.py
"""

# ---------- Constants ----------
ALARM_CATALOG = {
    101: ("Grid overvoltage", "minor"),
    102: ("Grid undervoltage", "minor"),
    201: ("DC insulation fault", "critical"),
    202: ("Ground fault", "critical"),
    301: ("Overtemperature derating", "minor"),
    302: ("Fan failure", "major"),
}
ALARM_LOG = [101, 301, 101, 201, 301, 301, 102, 999, 302, 101, 301, 201]
SEVERITY_ORDER = ["critical", "major", "minor", "unknown"]


# ---------- Calculation functions ----------
def count_by_code(log):
    """Return a dict {code: number of times it appears in log}."""
    counts = {}
    for code in log:
        counts[code] = counts.get(code, 0) + 1
    return counts


def describe(code):
    """Return (description, severity) for a code, or an 'unknown' pair."""
    return ALARM_CATALOG.get(code, ("UNKNOWN CODE", "unknown"))


def count_by_severity(code_counts):
    """Return a dict {severity: total alarms} from the per-code counts."""
    severity_counts = {}
    for code, n in code_counts.items():
        _, severity = describe(code)
        severity_counts[severity] = severity_counts.get(severity, 0) + n
    return severity_counts


# ---------- Main ----------
def main():
    print("=== Inverter alarm summary ===")
    print(f"Total alarms: {len(ALARM_LOG)}")

    code_counts = count_by_code(ALARM_LOG)
    print(f"{'Code':>4}  {'Description':<26} {'Severity':<9} {'Count':>5}")
    sorted_codes = sorted(code_counts.items(), key=lambda item: (-item[1], item[0]))
    for code, n in sorted_codes:
        description, severity = describe(code)
        print(f"{code:>4}  {description:<26} {severity:<9} {n:>5}")

    if code_counts:
        most_frequent_code, most_frequent_count = sorted_codes[0]
        most_frequent_description, _ = describe(most_frequent_code)
        print(
            f"Most frequent: {most_frequent_code} "
            f"{most_frequent_description} ({most_frequent_count} times)"
        )

    severity_counts = count_by_severity(code_counts)
    print("\nBy severity:")
    for severity in SEVERITY_ORDER:
        print(f"{severity}: {severity_counts.get(severity, 0)}")

    if severity_counts.get("critical", 0) > 0:
        print("ACTION REQUIRED: critical alarms present")
    if severity_counts.get("unknown", 0) > 0:
        print("Check the inverter manual for unknown codes")


# ---------- Entry point ----------
if __name__ == "__main__":
    main()