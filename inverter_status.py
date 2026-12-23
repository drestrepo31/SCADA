"""
inverter_status.py - Decode a 16-bit inverter status word into active flags.

The SCADA reads this word from a Modbus register; each bit is one flag.
Run: python3 inverter_status.py
"""

# 1. IMPORTS: none needed 

# 2. CONSTANTS
WORD_MAX = 0xFFFF  # largest value a 16-bit register can hold
KNOWN_MASK = 0x003F  # bits 0 to 5: the flags defined in STATUS_BITS

STATUS_BITS = {
    0: "Running",
    1: "Derating",
    2: "Grid fault",
    3: "Overtemperature",
    4: "Insulation fault",
    5: "Communication loss",
}


# 3. HELPER FUNCTIONS
def read_word(prompt):
    """Ask until the user types a valid integer (decimal, 0x hex or 0b binary)."""
    while True:
        text = input(prompt)
        try:
            return int(text, 0)
        except ValueError:
            print("  Not a valid number, use 20, 0x14 or 0b10100.")


# 4. CALCULATION FUNCTIONS
def decode_status(word):
    """Return the list of active flag names in the status word."""
    active = []
    for bit, name in STATUS_BITS.items():
        if word & (1 << bit):
            active.append(name)
    return active


# 5. MAIN
def main():
    # 5a. Input
    word = read_word("Status word (e.g. 0x0014): ")

    # 5b. Check
    if word < 0 or word > WORD_MAX:
        print("  Status word must be between 0 and 65535.")
        return
    

    # 5c. Calculation
    active = decode_status(word)

    # 5d. Results
    print(f" Word: 0x{word:04X}  (binary {word:016b})")
    if not active:
        print("No active flags (inverter stopped)")
    else:
        for name in active:
            print(f"  - {name}")

    unknown = word & ~KNOWN_MASK
    if unknown:
        print(f"  WARNING: unknown bits set: 0x{unknown:04X}")
    print(f" Word: 0x{word:04X}  (binary {word:016b})")
    if not active:
        print("No active flags (inverter stopped)")
    else:
        for name in active:
            print(name)

    if word & (1 << 0) and word & (1 << 2):
        print("WARNING: inconsistent status (running with grid fault)")


# 6. ENTRY POINT
if __name__ == "__main__":
    main()