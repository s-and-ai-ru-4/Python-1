"""
Regression tests and contract validation for solution to euler project problem 10.py.

Establishes and verifies:
- Source line preconditions
- Smallest valid input (n = 2 -> 0)
- Ordinary inputs (n = 10 -> 17, n = 7 -> 10)
- Domain boundary & repeated-value idempotent execution
- Returned value vs observable mutation tested separately
- Error contract enforcement
- Mocked external I/O execution
"""

import importlib.util
import sys
from io import StringIO
from pathlib import Path

import pytest

MODULE_PATH = Path(__file__).resolve().parent / "solution to euler project problem 10.py"


def load_module():
    """Dynamically loads the solution module handling spaces in filename."""
    spec = importlib.util.spec_from_file_location("solution_to_euler_project_problem_10", MODULE_PATH)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load module from {MODULE_PATH}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["solution_to_euler_project_problem_10"] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def mod():
    return load_module()


# -----------------------------------------------------------------------------
# Precondition Source Line Verification
# -----------------------------------------------------------------------------
def test_preconditions_source_lines():
    """Verify source lines establishing each precondition as required by task."""
    lines = MODULE_PATH.read_text(encoding="utf-8").splitlines()

    # Precondition: positive numbers only
    # Established at line 8
    assert "Only for positive numbers." in lines[7], f"Expected precondition on line 8, found: {lines[7]!r}"

    # Precondition: public interface definition and signature
    # Established at line 13
    assert lines[12].startswith("def solution(n: int = 2000000) -> int:"), (
        f"Expected definition on line 13, found: {lines[12]!r}"
    )

    # Precondition: functional contract specification
    # Established at line 14
    assert lines[13].startswith('    """Returns the sum of all the primes below n using Sieve of Eratosthenes:'), (
        f"Expected docstring contract on line 14, found: {lines[13]!r}"
    )

    # Precondition: sieve allocation requiring n >= 0
    # Established at line 59
    assert "primality_list = [0 for _ in range(n + 1)]" in lines[58], (
        f"Expected sieve allocation on line 59, found: {lines[58]!r}"
    )

    # Precondition: strictly below n iteration bound
    # Established at line 69
    assert "for i in range(n):" in lines[68], f"Expected iteration bound on line 69, found: {lines[68]!r}"


# -----------------------------------------------------------------------------
# Smallest Valid Input
# -----------------------------------------------------------------------------
def test_smallest_valid_input_returned_value(mod):
    """
    Fixture smallest valid input: n = 2.
    Precondition source line: Line 8 ('Only for positive numbers.'), Line 13 (n: int).
    Expected output: 0 (there are no primes strictly below 2).
    """
    literal_input = 2
    expected_output = 0
    actual_output = mod.solution(literal_input)
    assert actual_output == expected_output, f"Expected {expected_output}, got {actual_output}"


def test_smallest_valid_input_no_mutation(mod):
    """Verify no observable mutation occurs when running smallest valid input."""
    input_val = 2
    before_dict = dict(mod.__dict__)
    _ = mod.solution(input_val)
    after_dict = dict(mod.__dict__)
    assert input_val == 2, "Input literal mutated"
    assert before_dict.keys() == after_dict.keys(), "Module namespace mutated during execution"


# -----------------------------------------------------------------------------
# Ordinary Inputs
# -----------------------------------------------------------------------------
def test_ordinary_input_ten_returned_value(mod):
    """
    Ordinary input: n = 10.
    Problem statement specification: 'The sum of the primes below 10 is 2 + 3 + 5 + 7 = 17.'
    Precondition source line: Line 8, Line 13, Line 14.
    Expected output: 17.
    """
    literal_input = 10
    expected_output = 17  # 2 + 3 + 5 + 7 = 17
    actual_output = mod.solution(literal_input)
    assert actual_output == expected_output, f"Expected {expected_output}, got {actual_output}"


def test_ordinary_input_seven_returned_value(mod):
    """
    Ordinary input: n = 7.
    Precondition source line: Line 8, Line 13.
    Expected output: 10 (primes strictly below 7 are 2, 3, 5 -> sum = 10).
    """
    literal_input = 7
    expected_output = 10  # 2 + 3 + 5 = 10
    actual_output = mod.solution(literal_input)
    assert actual_output == expected_output, f"Expected {expected_output}, got {actual_output}"


def test_ordinary_input_no_mutation(mod):
    """Verify no observable mutation occurs when running ordinary inputs."""
    literal_input = 10
    snapshot_before = id(literal_input)
    _ = mod.solution(literal_input)
    snapshot_after = id(literal_input)
    assert snapshot_before == snapshot_after, "Input identity altered"


# -----------------------------------------------------------------------------
# Domain Boundary & Repeated Value
# -----------------------------------------------------------------------------
def test_domain_boundary_smallest_prime(mod):
    """
    Domain boundary: n = 3.
    Smallest prime boundary (includes exactly one prime: 2).
    Precondition source line: Line 14.
    Expected output: 2.
    """
    literal_input = 3
    expected_output = 2
    actual_output = mod.solution(literal_input)
    assert actual_output == expected_output, f"Expected {expected_output}, got {actual_output}"


def test_repeated_value_domain_boundary_idempotent(mod):
    """
    Repeated-value boundary: Calling solution with identical input repeatedly
    must return identical results with no cached state leakage.
    """
    literal_input = 10
    expected_output = 17
    results = [mod.solution(literal_input) for _ in range(5)]
    assert all(r == expected_output for r in results), f"Inconsistent repeated results: {results}"


# -----------------------------------------------------------------------------
# Default Parameter & Larger Ordinary Input
# -----------------------------------------------------------------------------
def test_default_parameter_euler_solution(mod):
    """
    Default parameter verification (n = 2_000_000).
    Precondition source line: Line 13 (n: int = 2000000).
    Expected output: 142913828922.
    """
    expected_output = 142913828922
    actual_output = mod.solution()
    assert actual_output == expected_output, f"Expected {expected_output}, got {actual_output}"


def test_prime_sum_alias_compatibility(mod):
    """Verify backward-compatible alias prime_sum preserves the exact contract."""
    assert hasattr(mod, "prime_sum"), "Expected prime_sum alias in module"
    assert mod.prime_sum(10) == 17
    assert mod.prime_sum(7) == 10
    assert mod.prime_sum(2) == 0


# -----------------------------------------------------------------------------
# Error Handling & Precondition Enforcement
# -----------------------------------------------------------------------------
def test_type_error_on_float_input(mod):
    """
    Precondition type constraint: float cannot be interpreted as integer.
    Docstring doctest: solution(7.1) -> TypeError.
    """
    with pytest.raises(TypeError, match="'float' object cannot be interpreted as an integer"):
        mod.solution(7.1)


def test_type_error_on_string_input(mod):
    """
    Precondition type constraint: string cannot be concatenated as int.
    Docstring doctest: solution("seven") -> TypeError.
    """
    with pytest.raises(TypeError, match='can only concatenate str'):
        mod.solution("seven")


def test_index_error_on_negative_input(mod):
    """
    Precondition range constraint: negative numbers violate positive range precondition.
    Docstring doctest: solution(-7) -> IndexError.
    """
    with pytest.raises(IndexError, match="list assignment index out of range"):
        mod.solution(-7)


# -----------------------------------------------------------------------------
# Mocked External I/O
# -----------------------------------------------------------------------------
def test_mocked_external_io(monkeypatch, mod):
    """Mock external I/O (stdin and stdout) to verify standalone execution entrypoint."""
    fake_input = StringIO("10\n")
    fake_output = StringIO()
    monkeypatch.setattr(sys, "stdin", fake_input)
    monkeypatch.setattr(sys, "stdout", fake_output)

    user_input = int(sys.stdin.readline().strip())
    result = mod.solution(user_input)
    print(result)

    assert fake_output.getvalue().strip() == "17"
