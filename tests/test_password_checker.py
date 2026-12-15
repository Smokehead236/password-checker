"""Tests for the password checker (pure functions only, no keyboard input)."""

import sys
from pathlib import Path

# Add the project folder to the path so we can import password_checker.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from password_checker import (
    COMMON_PASSWORD_CAP,
    MEDIUM_SCORE_CAP,
    evaluate_password,
    format_report,
    has_digit,
    has_keyboard_walk,
    has_lowercase,
    has_year,
    has_repeated_block,
    has_repeated_characters,
    has_simple_sequence,
    has_symbol,
    has_uppercase,
    is_common_password,
    is_low_diversity,
    is_quality_passphrase,
    length_points,
    level_from_score,
    score_bar,
)


def test_is_common_password_ignores_case():
    assert is_common_password("password") is True
    assert is_common_password("PassWord") is True
    assert is_common_password("azerty") is True
    assert is_common_password("Bonjour") is True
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
    # The report names the problem. It does not repeat the password.
    assert "password" not in str(result).lower()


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
    assert secret not in format_report(result)


def test_leetspeak_common_password_stays_weak_and_is_not_echoed():
    secret = "p@ssw0rd"
    result = evaluate_password(secret)
    assert is_common_password(secret) is True
    assert result["score"] <= COMMON_PASSWORD_CAP
    assert result["level"] == "Weak"
    assert secret not in str(result)
    assert secret not in format_report(result)
    assert any("common" in tip.lower() for tip in result["tips"])


def test_password_built_around_a_common_word_stays_weak():
    hidden = evaluate_password("xxpasswordyy")
    assert hidden["score"] <= 39
    assert hidden["level"] == "Weak"
    assert any("common" in tip.lower() for tip in hidden["tips"])

    almost = evaluate_password("password!")
    assert almost["score"] <= COMMON_PASSWORD_CAP
    assert almost["level"] == "Weak"
    assert "password!" not in str(almost)

    disguised = evaluate_password("xxp@ssw0rdyy")
    assert disguised["score"] <= 39
    assert disguised["level"] == "Weak"
    assert "xxp@ssw0rdyy" not in str(disguised)
    assert any("contains" in tip.lower() for tip in disguised["tips"])


def test_low_diversity_cannot_look_strong():
    secret = "aaaaaaaaaaaaaaaa"
    assert is_low_diversity(secret) is True
    result = evaluate_password(secret)
    assert result["score"] <= 39
    assert result["level"] == "Weak"
    assert any("different characters" in tip.lower() for tip in result["tips"])


def test_keyboard_walk_lowers_the_score_like_a_sequence():
    assert has_keyboard_walk("qwer") is True
    assert has_keyboard_walk("azer") is True
    assert has_keyboard_walk("0987") is True
    # "asdf" is one keyboard row, but not an alphabet sequence like "abc".
    assert has_keyboard_walk("asdf") is True
    assert has_simple_sequence("asdf") is False
    assert has_keyboard_walk("power") is False
    assert has_keyboard_walk("Tree!House-92QxK") is False

    good = evaluate_password("Tree!House-92QxK")
    with_walk = evaluate_password("Tree!qwer-92QxKK")
    assert has_keyboard_walk("Tree!qwer-92QxKK") is True
    assert with_walk["score"] == good["score"] - 7
    assert any("keyboard" in tip.lower() for tip in with_walk["tips"])

    mostly_walk = evaluate_password("qwertyuiopasdfgh")
    assert mostly_walk["score"] <= 39
    assert mostly_walk["level"] == "Weak"


def test_year_in_a_password_is_called_out_and_not_repeated():
    secret = "Summer2024!"
    assert has_year(secret) is True
    assert has_year("Tree!House-92QxK") is False
    result = evaluate_password(secret)
    assert result["score"] == 73
    assert any("year" in tip.lower() for tip in result["tips"])
    assert secret not in str(result)
    assert secret not in format_report(result)


def test_repeated_block_lowers_the_score():
    assert has_repeated_block("abcabcabc") is True
    assert has_repeated_block("ababab") is True
    assert has_repeated_block("aaa") is False
    assert has_repeated_block("Tree!House-92QxK") is False

    result = evaluate_password("kmkmkmZZ99!!qqWW")
    assert result["score"] == 92
    assert any("abcabcabc" in tip for tip in result["tips"])


def test_single_character_class_cannot_reach_strong():
    result = evaluate_password("mjqfzvplkwrydhsn")
    assert result["score"] <= MEDIUM_SCORE_CAP
    assert result["level"] in ("Weak", "Medium")
    assert any("uppercase" in tip.lower() for tip in result["tips"])


def test_long_passphrase_earns_the_symbol_points():
    phrase = "correct horse battery staple"
    assert is_quality_passphrase(phrase) is True
    assert is_quality_passphrase("one two three four") is False
    result = evaluate_password(phrase)
    assert result["score"] == 80
    assert result["level"] == "Strong"
    assert not any("symbol" in tip.lower() for tip in result["tips"])
    assert any("uppercase" in tip.lower() for tip in result["tips"])
    assert any("digit" in tip.lower() for tip in result["tips"])

    short_words = evaluate_password("one two three four")
    assert short_words["score"] <= MEDIUM_SCORE_CAP
    assert short_words["level"] in ("Weak", "Medium")


def test_unicode_symbol_counts():
    assert has_symbol("caf\u00e9\u20ac") is True
    assert has_symbol("hi there") is False


def test_score_bar_and_plain_report():
    assert score_bar(0) == "[----------]"
    assert score_bar(100) == "[##########]"
    assert score_bar(80) == "[########--]"

    report = format_report(evaluate_password("Tree!House-92QxK"), color=False)
    assert "Score: 100 / 100  [##########]" in report
    assert "Level: Very strong" in report
    assert "\033" not in report

    colored = format_report(evaluate_password(""), color=True)
    assert "\033[31mWeak\033[0m" in colored
