import math
import re


def clean_phone(number):
    """Normalize an Indian phone number to 10 digits, or return None."""
    if number is None:
        return None

    if isinstance(number, float) and math.isnan(number):
        return None

    number = str(number).strip()

    if number.upper() in {"", "N/A", "NA", "NONE", "NULL", "NAN"}:
        return None

    # Numeric sources sometimes serialize integer phone values as floats.
    if re.fullmatch(r"\d+\.0", number):
        number = number[:-2]

    number = re.sub(r"[\s()\-]", "", number)

    if number.startswith("+91"):
        number = number[3:]
    elif number.startswith("91") and len(number) == 12:
        number = number[2:]
    elif number.startswith("0") and len(number) == 11:
        number = number[1:]

    if re.fullmatch(r"\d{10}", number) and number != "0000000000":
        return number

    return None


if __name__ == "__main__":
    test_cases = {
        "plain 10-digit number": ("9876543210", "9876543210"),
        "spaces and hyphens": ("9 8765-43210", "9876543210"),
        "+91 prefix": ("+91 98765-43210", "9876543210"),
        "91 prefix without plus": ("919876543210", "9876543210"),
        "leading zero": ("09876543210", "9876543210"),
        "parentheses and +91": ("(+91) 7373373562", "7373373562"),
        "float-like phone": (9876543210.0, "9876543210"),
        "short number": ("12345", None),
        "placeholder": ("N/A", None),
        "zero": (0, None),
        "all-zero number": ("0000000000", None),
        "missing value": (None, None),
    }

    for label, (value, expected) in test_cases.items():
        actual = clean_phone(value)
        assert actual == expected, (
            f"{label}: expected {expected!r}, got {actual!r}"
        )

    print(f"All {len(test_cases)} phone-cleaning tests passed.")
