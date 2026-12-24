"""Tests for the window version. The window is created but stays hidden."""

import sys
import tkinter as tk
from pathlib import Path

import pytest

# Add the project folder to the path so we can import password_checker_gui.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from password_checker_gui import (
    CONTENT_WIDTH,
    HIDDEN_CHARACTER,
    LEVEL_COLORS,
    PasswordWindow,
    check_rules,
    simple_level,
)


@pytest.fixture(scope="module")
def root():
    try:
        root = tk.Tk()
    except tk.TclError:
        pytest.skip("no screen available to open a window")
    root.withdraw()
    yield root
    root.destroy()


@pytest.fixture
def window(root):
    window = PasswordWindow(root)
    yield window
    for child in root.winfo_children():
        child.destroy()


def bar_width(window):
    return window.bar.coords(window.bar_fill)[2]


def test_simple_level_has_only_three_names():
    assert simple_level("Weak") == "Weak"
    assert simple_level("Medium") == "Medium"
    assert simple_level("Strong") == "Strong"
    assert simple_level("Very strong") == "Strong"


def test_check_rules_looks_at_length_and_character_types():
    assert [passed for _, passed in check_rules("")] == [False] * 5
    assert [passed for _, passed in check_rules("abcdefgh")] == [True, True, False, False, False]
    assert [passed for _, passed in check_rules("A1!")] == [False, False, True, True, True]
    assert [passed for _, passed in check_rules("Tree!House-92QxK")] == [True] * 5


@pytest.mark.parametrize(
    "password, level",
    [
        ("Short1!", "Weak"),
        ("p@ssw0rd", "Weak"),
        ("mjqfzvplkwrydhsn", "Medium"),
        ("Tree!House-92QxK", "Strong"),
    ],
)
def test_window_shows_the_level_with_its_color(window, password, level):
    window.password.set(password)
    assert window.level_label.cget("text") == f"Strength: {level}"
    assert window.bar.itemcget(window.bar_fill, "fill") == LEVEL_COLORS[level]
    assert 0 < bar_width(window) <= CONTENT_WIDTH


def test_window_goes_back_to_neutral_when_the_field_is_emptied(window):
    window.password.set("Tree!House-92QxK")
    window.password.set("")
    assert window.level_label.cget("text") == "Strength: -"
    assert bar_width(window) == 0


def test_button_shows_then_hides_the_password(window):
    assert window.entry.cget("show") == HIDDEN_CHARACTER
    window.toggle_button.invoke()
    assert window.entry.cget("show") == ""
    assert window.toggle_button.cget("text") == "Hide"
    window.toggle_button.invoke()
    assert window.entry.cget("show") == HIDDEN_CHARACTER
    assert window.toggle_button.cget("text") == "Show"


def test_password_is_never_printed_or_repeated_in_the_window(window, capsys):
    secret = "Summer2024!"
    window.password.set(secret)
    shown = [window.level_label.cget("text"), window.advice_label.cget("text")]
    shown += [label.cget("text") for label in window.rule_labels]
    assert secret not in "".join(shown)
    output = capsys.readouterr()
    assert output.out == ""
    assert output.err == ""
