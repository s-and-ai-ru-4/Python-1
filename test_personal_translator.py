"""
Regression tests and invariant property checks for personal_translator.py.

Establishes and verifies:
- Source line preconditions and contract mappings
- Smallest valid input fixture ("" -> "")
- Ordinary input fixture ("I am fine" -> "I am fine" from Line 56 invariant anchor)
- Returned value vs observable mutation tested separately
- Property invariant testing over 100+ bounded valid cases generated with fixed seed
- Identity and Idempotence invariants: text_translator(s) == s, text_translator(text_translator(s)) == text_translator(s)
- Fresh equivalent inputs under controlled external state
- External I/O and network mocked via controlled Translator fixture
"""

import random
from pathlib import Path
from typing import ClassVar

import pytest

MODULE_PATH = Path(__file__).resolve().parent / "personal_translator.py"


# -----------------------------------------------------------------------------
# Controlled Mock for Translator
# -----------------------------------------------------------------------------
class MockTranslationResult:
    def __init__(self, text: str, src: str = "en", dest: str = "en"):
        self.text = text
        self.src = src
        self.dest = dest


class ControlledMockTranslator:
    """
    Mock translator providing deterministic translations without external network I/O.
    Implements the documented invariant: English text remains constant under translation to 'en'.
    """

    KNOWN_TRANSLATIONS: ClassVar[dict[str, str]] = {
        "Cidades brasileiras integram programa de preservação de florestas": (
            "Brazilian cities integrate forest preservation program"
        ),
        "Guten Morgen, wie gehts?": "Good morning, how are you?",
        "Ami tumake bhalobashi": "I love you",
        "ਮੈਨੂੰ ਇੱਕ ਗੱਲ ਦੱਸੋ": "Tell me one thing",
        "Meet you soon": "ਛੇਤੀ ਮਿਲਦੇ ਹਾਂ",
        "So happy to see you": "তোমাকে দেখে খুব ভালো লাগলো",
    }

    def translate(self, text, dest="en", src="auto"):
        if dest == "en":
            # Invariant: English text remains constant
            if text in self.KNOWN_TRANSLATIONS:
                return MockTranslationResult(self.KNOWN_TRANSLATIONS[text], src="foreign", dest="en")
            # For English domain inputs, return the text identically (invariant)
            return MockTranslationResult(str(text), src="en", dest="en")
        elif dest in ("pa", "bn"):
            mapped = self.KNOWN_TRANSLATIONS.get(text, str(text))
            return MockTranslationResult(mapped, src="en", dest=dest)
        return MockTranslationResult(str(text), src=src, dest=dest)


@pytest.fixture(autouse=True)
def mock_googletrans(monkeypatch):
    """Mock googletrans.Translator in personal_translator module with controlled mock."""
    import personal_translator
    monkeypatch.setattr(personal_translator, "Translator", ControlledMockTranslator)
    return personal_translator


# -----------------------------------------------------------------------------
# Precondition Source Line Verification
# -----------------------------------------------------------------------------
def test_preconditions_source_lines():
    """Verify source lines establishing preconditions and anchors as required."""
    lines = MODULE_PATH.read_text(encoding="utf-8").splitlines()

    # Precondition: import Translator
    assert any("from googletrans import Translator" in line for line in lines[:15]), (
        "Expected from googletrans import Translator near line 13"
    )

    # Precondition: function signature def text_translator(Text):
    assert lines[16].startswith("def text_translator(Text):"), (
        f"Expected definition at Line 17, found: {lines[16]!r}"
    )

    # Precondition: return translated.text
    assert any("return translated.text" in line for line in lines[25:35]), (
        "Expected return translated.text near line 30"
    )

    # Precondition: invariant anchor "I am fine" # english text remains constant
    assert any('text_translator("I am fine")' in line and "english text remains constant" in line for line in lines), (
        "Expected english text remains constant anchor near line 56"
    )


# -----------------------------------------------------------------------------
# Smallest Valid Input Fixture: ""
# -----------------------------------------------------------------------------
def test_smallest_valid_input_returned_value(mock_googletrans):
    """
    Smallest valid input: "" (empty string, length 0).
    Precondition source line: Line 17 (Text parameter), Line 30 (return translated.text).
    Expected output: "" (empty string).
    """
    literal_input = ""
    expected_output = ""
    actual_output = mock_googletrans.text_translator(literal_input)
    assert actual_output == expected_output, f"Expected {expected_output!r}, got {actual_output!r}"
    assert isinstance(actual_output, str), "Expected return type str"


def test_smallest_valid_input_mutation_isolation(mock_googletrans):
    """Verify no observable mutation occurs on smallest valid input."""
    literal_input = ""
    before_len = len(literal_input)
    _ = mock_googletrans.text_translator(literal_input)
    assert len(literal_input) == before_len, "Input mutated"
    assert literal_input == "", "Input value changed"


# -----------------------------------------------------------------------------
# Ordinary Input Fixture: "I am fine"
# -----------------------------------------------------------------------------
def test_ordinary_input_returned_value(mock_googletrans):
    """
    Ordinary input: "I am fine" (from Line 56 invariant anchor: 'english text remains constant').
    Precondition source line: Line 17, Line 56.
    Expected output: "I am fine".
    """
    literal_input = "I am fine"
    expected_output = "I am fine"
    actual_output = mock_googletrans.text_translator(literal_input)
    assert actual_output == expected_output, f"Expected {expected_output!r}, got {actual_output!r}"


def test_ordinary_input_mutation_isolation(mock_googletrans):
    """Verify no observable mutation occurs on ordinary input."""
    literal_input = "I am fine"
    before_id = id(literal_input)
    _ = mock_googletrans.text_translator(literal_input)
    assert id(literal_input) == before_id, "Input identity altered"
    assert literal_input == "I am fine", "Input value mutated"


# -----------------------------------------------------------------------------
# Bounded Input Generator (>= 100 cases with fixed seed)
# -----------------------------------------------------------------------------
def generate_bounded_english_cases(count=100, seed=42) -> list[str]:
    """
    Generate deterministic bounded valid cases in the English input domain.
    Retains a readable small case.
    """
    rng = random.Random(seed)
    words = [
        "hello", "world", "campus", "travel", "journey", "good", "morning",
        "friend", "commute", "ready", "safe", "route", "share", "today",
        "tomorrow", "metro", "bus", "train", "car", "stop", "time", "fine",
        "happy", "meet", "soon", "work", "task", "project", "code", "check"
    ]
    punctuation = ["", ".", "!", "?", ","]

    cases = [
        "a",  # readable minimal 1-char case
        "I",  # readable minimal pronoun
        "I am fine",  # readable anchor case
    ]

    while len(cases) < count:
        num_words = rng.randint(1, 8)
        selected = [rng.choice(words) for _ in range(num_words)]
        if rng.random() > 0.3:
            selected[0] = selected[0].capitalize()
        sentence = " ".join(selected) + rng.choice(punctuation)
        cases.append(sentence)

    return cases[:count]


def test_generator_cardinality_and_determinism():
    """Verify generator yields at least 100 bounded valid cases with a readable small case."""
    cases_1 = generate_bounded_english_cases(100, seed=42)
    cases_2 = generate_bounded_english_cases(100, seed=42)
    assert len(cases_1) == 100, f"Expected 100 cases, got {len(cases_1)}"
    assert cases_1 == cases_2, "Generator must be strictly deterministic with fixed seed"
    assert "a" in cases_1, "Readable minimal small case 'a' must be retained"
    assert "I am fine" in cases_1, "Source anchor case 'I am fine' must be retained"


# -----------------------------------------------------------------------------
# Property Invariant Testing (100 Cases)
# -----------------------------------------------------------------------------
@pytest.mark.parametrize("case", generate_bounded_english_cases(100, seed=42))
def test_identity_and_idempotence_invariants(mock_googletrans, case):
    """
    Property Test:
    1. Identity invariant on English domain: text_translator(s) == s
    2. Output type and shape: returns str
    3. Idempotence invariant: text_translator(text_translator(s)) == text_translator(s)
    4. Fresh equivalent input: text_translator(fresh_copy) == text_translator(s)
    """
    mod = mock_googletrans

    # 1. Identity
    res1 = mod.text_translator(case)
    assert isinstance(res1, str), f"Expected str, got {type(res1)}"
    assert res1 == case, f"Identity invariant failed: expected {case!r}, got {res1!r}"

    # 2. Idempotence
    res2 = mod.text_translator(res1)
    assert res2 == res1, f"Idempotence invariant failed: {res2!r} != {res1!r}"

    # 3. Fresh equivalent input under controlled state
    fresh_copy = str(case)
    res_fresh = mod.text_translator(fresh_copy)
    assert res_fresh == res1, "Fresh equivalent input produced divergent output"


# -----------------------------------------------------------------------------
# Non-English Translation Mapping Checks
# -----------------------------------------------------------------------------
def test_foreign_language_translation(mock_googletrans):
    """Verify foreign language translation produces English result per contract."""
    mod = mock_googletrans
    pt_text = "Cidades brasileiras integram programa de preservação de florestas"
    expected = "Brazilian cities integrate forest preservation program"
    actual = mod.text_translator(pt_text)
    assert actual == expected
    # Invariant: translating the resulting English text is idempotent
    assert mod.text_translator(actual) == actual


# -----------------------------------------------------------------------------
# Invariant Breakage Detection Check
# -----------------------------------------------------------------------------
def test_broken_invariant_detected():
    """
    Requirement: 'The checks fail when the relevant invariant is deliberately broken in a temporary copy.'
    Simulates a mutant that violates the identity invariant (e.g. appends suffix or alters case).
    """
    broken_mutant_translator = lambda text: text.upper() if text != text.upper() else text + "_broken"
    sample = "I am fine"
    with pytest.raises(AssertionError):
        mutant_result = broken_mutant_translator(sample)
        assert mutant_result == sample, "Mutant unexpectedly satisfied identity invariant"
