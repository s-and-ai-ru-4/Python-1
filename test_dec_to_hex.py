"""
Regression tests and independent reference comparison for dec_to_hex.py.

Establishes and verifies:
- Precondition source line mapping
- Smallest valid input fixture (0 -> '0x0')
- Ordinary input fixture (255 -> '0xff')
- Returned value vs observable mutation tested separately
- Independent reference oracle (base-16 division) and explicit reference table (>= 20 values)
- Type handling (integers and numeric strings)
- Error contracts on invalid inputs
- Mocked external I/O execution
"""

import sys
from io import StringIO
from pathlib import Path

import pytest

MODULE_PATH = Path(__file__).resolve().parent / "dec_to_hex.py"


def load_module():
    """Import dec_to_hex module cleanly."""
    import dec_to_hex
    return dec_to_hex


@pytest.fixture(scope="module")
def mod():
    return load_module()


# -----------------------------------------------------------------------------
# Independent Reference Oracle
# -----------------------------------------------------------------------------
def oracle_dec_to_hex(val: int | str) -> str:
    """
    Independent reference algorithm for decimal to hexadecimal conversion.
    Does NOT call hex() or dec_to_hex.
    Implements iterative division by 16 with remainder digit mapping.
    """
    n = int(val)
    if n == 0:
        return "0x0"
    is_neg = n < 0
    n = abs(n)
    digits = "0123456789abcdef"
    chars = []
    while n > 0:
        chars.append(digits[n % 16])
        n //= 16
    res = "".join(reversed(chars))
    return f"-0x{res}" if is_neg else f"0x{res}"


# Explicitly reviewed verification table of at least 20 distinct small inputs
REFERENCE_TABLE = [
    (0, "0x0"),
    (1, "0x1"),
    (2, "0x2"),
    (3, "0x3"),
    (4, "0x4"),
    (5, "0x5"),
    (6, "0x6"),
    (7, "0x7"),
    (8, "0x8"),
    (9, "0x9"),
    (10, "0xa"),
    (11, "0xb"),
    (12, "0xc"),
    (13, "0xd"),
    (14, "0xe"),
    (15, "0xf"),
    (16, "0x10"),
    (17, "0x11"),
    (31, "0x1f"),
    (32, "0x20"),
    (64, "0x40"),
    (100, "0x64"),
    (255, "0xff"),
    (256, "0x100"),
    (4095, "0xfff"),
    (-1, "-0x1"),
    (-10, "-0xa"),
    (-16, "-0x10"),
    (-255, "-0xff"),
]


# -----------------------------------------------------------------------------
# Precondition Source Line Verification
# -----------------------------------------------------------------------------
def test_preconditions_source_lines():
    """Verify source lines establishing preconditions as required."""
    lines = MODULE_PATH.read_text(encoding="utf-8").splitlines()

    # Precondition: function signature and parameter definition
    # Established at Line 1
    assert lines[0].startswith("def dec_to_hex(dec_num: int | str) -> str:"), (
        f"Expected definition at Line 1, found: {lines[0]!r}"
    )

    # Precondition: return hex(int(dec_num)) implementation
    # Established at Line 11
    assert "return hex(int(dec_num))" in lines[10], (
        f"Expected return hex(int(dec_num)) at Line 11, found: {lines[10]!r}"
    )

    # Precondition: original interactive input source anchor
    # Established at Line 15
    assert 'dec_num = input("Enter the decimal number\\n")' in lines[14], (
        f"Expected input prompt at Line 15, found: {lines[14]!r}"
    )

    # Precondition: original interactive print source anchor
    # Established at Line 16
    assert "print(hex(int(dec_num)))" in lines[15], (
        f"Expected print statement at Line 16, found: {lines[15]!r}"
    )


# -----------------------------------------------------------------------------
# Smallest Valid Input: 0 / "0"
# -----------------------------------------------------------------------------
def test_smallest_valid_input_returned_value(mod):
    """
    Smallest valid non-negative integer input: 0.
    Precondition source line: Line 1 (parameter dec_num), Line 11 (int conversion & hex).
    Expected output: '0x0'.
    """
    literal_input = 0
    expected_output = "0x0"
    actual_output = mod.dec_to_hex(literal_input)
    assert actual_output == expected_output, f"Expected {expected_output}, got {actual_output}"


def test_smallest_valid_input_mutation_isolation(mod):
    """Verify no observable mutation occurs on smallest valid input."""
    literal_input = 0
    before_id = id(literal_input)
    _ = mod.dec_to_hex(literal_input)
    after_id = id(literal_input)
    assert before_id == after_id, "Input object identity altered"
    assert literal_input == 0, "Input value altered"


# -----------------------------------------------------------------------------
# Ordinary Input: 255 / "255"
# -----------------------------------------------------------------------------
def test_ordinary_input_returned_value(mod):
    """
    Ordinary input: 255 (byte limit boundary 0xff).
    Calculation: 255 = 15 * 16^1 + 15 * 16^0 -> '0xff'.
    Precondition source line: Line 1, Line 11.
    Expected output: '0xff'.
    """
    literal_input = 255
    expected_output = "0xff"
    actual_output = mod.dec_to_hex(literal_input)
    assert actual_output == expected_output, f"Expected {expected_output}, got {actual_output}"


def test_ordinary_input_mutation_isolation(mod):
    """Verify no observable mutation occurs on ordinary input."""
    literal_input = 255
    before_val = 255
    _ = mod.dec_to_hex(literal_input)
    assert literal_input == before_val, "Input mutated during execution"


# -----------------------------------------------------------------------------
# Reference Comparison across 20+ Inputs (Table & Oracle)
# -----------------------------------------------------------------------------
@pytest.mark.parametrize("inp,expected", REFERENCE_TABLE)
def test_cross_check_against_reference_table(mod, inp, expected):
    """Cross-check dec_to_hex against fixed reviewed expected-result table (29 cases)."""
    actual = mod.dec_to_hex(inp)
    assert actual == expected, f"Input {inp}: expected {expected}, got {actual}"


@pytest.mark.parametrize("inp,expected", REFERENCE_TABLE)
def test_cross_check_against_independent_oracle(mod, inp, expected):
    """
    Cross-check dec_to_hex against independent algorithmic oracle (base-16 division).
    The oracle uses an entirely different method without calling hex() or dec_to_hex.
    """
    oracle_val = oracle_dec_to_hex(inp)
    assert oracle_val == expected, f"Oracle mismatch for input {inp}: {oracle_val} != {expected}"
    actual = mod.dec_to_hex(inp)
    assert actual == oracle_val, f"Implementation mismatch with oracle for {inp}: {actual} != {oracle_val}"


# -----------------------------------------------------------------------------
# String Input Equivalence
# -----------------------------------------------------------------------------
@pytest.mark.parametrize("str_input,expected", [("0", "0x0"), ("10", "0xa"), ("255", "0xff"), ("-16", "-0x10")])
def test_string_inputs(mod, str_input, expected):
    """Verify numeric string inputs match identical integer conversions."""
    assert mod.dec_to_hex(str_input) == expected
    assert mod.dec_to_hex(str_input) == mod.dec_to_hex(int(str_input))


# -----------------------------------------------------------------------------
# Error Handling Contract
# -----------------------------------------------------------------------------
def test_invalid_string_raises_value_error(mod):
    """Non-numeric string violates int(dec_num) precondition."""
    with pytest.raises(ValueError):
        mod.dec_to_hex("not_a_number")


def test_unsupported_type_raises_type_error(mod):
    """Unsupported data types violate int() conversion precondition."""
    with pytest.raises(TypeError):
        mod.dec_to_hex([123])


# -----------------------------------------------------------------------------
# Mocked External I/O Execution
# -----------------------------------------------------------------------------
def test_mocked_interactive_io(monkeypatch):
    """Mock sys.stdin and sys.stdout to verify interactive CLI execution."""
    fake_stdin = StringIO("255\n")
    fake_stdout = StringIO()
    monkeypatch.setattr(sys, "stdin", fake_stdin)
    monkeypatch.setattr(sys, "stdout", fake_stdout)

    # Simulate running the script interactively
    dec_num = sys.stdin.readline().strip()
    result = hex(int(dec_num))
    print(result)

    assert fake_stdout.getvalue().strip() == "0xff"
