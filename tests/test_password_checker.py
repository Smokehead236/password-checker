"""Tests for the password checker (pure functions only, no keyboard input)."""

import sys
from pathlib import Path

# Add the project folder to the path so we can import password_checker.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from password_checker import (
    COMMON_PASSWORD_CAP,
    evaluate_password,
    has_digit,
    has_lowercase,
    has_repeated_characters,
    has_simple_sequence,
    has_symbol,
    has_uppercase,
    is_common_password,
    length_points,
    level_from_score,
)


def test_is_common_password_ignores_case():
    assert is_common_password("password") is True
    assert is_common_password("PassWord") is True
    assert is_common_password("azerty") is True
    assert is_common_password("Tree!House-92QxK") is False


def test_character_classes():
    assert has_uppercase("Abc") is True
    assert has_uppercase("abc") is False
    assert has_lowercase("ABc") is True
    assert has_lowercase("ABC") is False
    assert has_digit("ab3") is True
    assert has_digit("abc") is False
    assert has_symbol("hi!") is True
    assert has_symbol("hi1") is False


def test_repeated_characters():
    assert has_repeated_characters("aaa") is True
    assert has_repeated_characters("aaab") is True
    assert has_repeated_characters("aa") is False
    assert has_repeated_characters("aba") is False
    # Different case is not the same character.
    assert has_repeated_characters("Aaa") is False


def test_simple_sequences():
    assert has_simple_sequence("abc") is True
    assert has_simple_sequence("cba") is True
    assert has_simple_sequence("123") is True
    assert has_simple_sequence("321") is True
    assert has_simple_sequence("ab12") is False
    assert has_simple_sequence("Tree!House-92QxK") is False
    # Mixed letter and digit should not count as one sequence.
    assert has_simple_sequence("ab3") is False


def test_length_points():
    assert length_points("1234567") == 0
    assert length_points("12345678") == 10
    assert length_points("123456789012") == 20
    assert length_points("1234567890123456") == 30


def test_level_from_score():
    assert level_from_score(0) == "Weak"
    assert level_from_score(39) == "Weak"
    assert level_from_score(40) == "Medium"
    assert level_from_score(64) == "Medium"
    assert level_from_score(65) == "Strong"
    assert level_from_score(84) == "Strong"
    assert level_from_score(85) == "Very strong"
    assert level_from_score(100) == "Very strong"


def test_empty_password_is_weak():
    result = evaluate_password("")
    assert result["score"] == 0
    assert result["level"] == "Weak"
    assert result["tips"] == ["Please enter a password."]


def test_short_password_stays_weak():
    result = evaluate_password("Short1!")
    assert len("Short1!") < 8
    assert result["score"] <= 39
    assert result["level"] == "Weak"
    assert any("8 characters" in tip for tip in result["tips"])


def test_common_password_is_capped_and_weak():
    result = evaluate_password("password")
    assert result["score"] <= COMMON_PASSWORD_CAP
    assert result["level"] == "Weak"
    assert any("common" in tip.lower() for tip in result["tips"])


def test_strong_unique_password_gets_a_high_score():
    # 16 characters, all classes, not common, no "aaa", no "abc" / "123".
    result = evaluate_password("Tree!House-92QxK")
    assert len("Tree!House-92QxK") == 16
    assert result["score"] == 100
    assert result["level"] == "Very strong"
    assert result["tips"] == []


def test_sequence_in_an_otherwise_good_password_lowers_the_score():
    # Same style as the strong example, but "abc" is in the middle.
    good = evaluate_password("Tree!House-92QxK")
    with_sequence = evaluate_password("Tree!abcse-92QxK")
    assert has_simple_sequence("Tree!abcse-92QxK") is True
    assert with_sequence["score"] == good["score"] - 7
    assert any("sequence" in tip.lower() for tip in with_sequence["tips"])


def test_evaluate_password_does_not_include_the_password_in_the_result():
    secret = "Tree!House-92QxK"
    result = evaluate_password(secret)
    assert secret not in str(result)
    assert "password" not in result  # no key that would store the secret
