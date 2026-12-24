"""
Password Checker - window version
---------------------------------
The same local tool as password_checker.py, but in a desktop window.

Privacy: the password is never saved to a file, never logged and never sent
anywhere. It only stays in memory while the window is open.
"""

import tkinter as tk
from tkinter import ttk

# The analysis already exists in password_checker.py, so we reuse it here.
# This file only takes care of the window.
from password_checker import (
    evaluate_password,
    has_digit,
    has_lowercase,
    has_symbol,
    has_uppercase,
)

# Colors are written as "#RRGGBB": how much red, green and blue to mix.
LEVEL_COLORS = {
    "Weak": "#c62828",
    "Medium": "#b45309",
    "Strong": "#2e7d32",
}
GREY = "#5f6368"
EMPTY_BAR_COLOR = "#dddddd"

# Sizes in pixels (the small dots that make up the screen).
CONTENT_WIDTH = 440
BAR_HEIGHT = 18
# Room for the longest advice, so the window keeps the same size as you type.
ADVICE_HEIGHT = 160

# The bar is never drawn shorter than this, so its color stays visible.
MIN_BAR_PERCENT = 5

# The character shown instead of each letter while the password is hidden.
HIDDEN_CHARACTER = "\u2022"


def simple_level(level):
    """Return Weak, Medium or Strong ("Very strong" is shown as Strong)."""
    if level == "Very strong":
        return "Strong"
    return level


def check_rules(password):
    """Return a list of (text, passed) pairs, one for each basic rule."""
    return [
        ("At least 8 characters", len(password) >= 8),
        ("Lowercase letter (a-z)", has_lowercase(password)),
        ("Uppercase letter (A-Z)", has_uppercase(password)),
        ("Digit (0-9)", has_digit(password)),
        ("Symbol (! ? # @ ...)", has_symbol(password)),
    ]


# A class groups data and functions that belong together.
# Here it groups everything the window needs. "self" means "this window":
# self.entry is the password field of this window, and so on.
class PasswordWindow:
    """The window: a password field, a button, a colored bar and some advice."""

    def __init__(self, root):
        """Create everything that is visible in the window."""
        self.root = root
        self.root.title("Password Checker")
        self.root.resizable(False, False)

        # A frame is an invisible box that holds the other elements.
        frame = ttk.Frame(root, padding=20)
        frame.grid()

        ttk.Label(frame, text="Password Checker", font=("Segoe UI", 18, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w"
        )
        ttk.Label(
            frame,
            text="Everything stays on this computer. Nothing is saved or sent.",
            foreground=GREY,
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 14))

        # A StringVar is a text that tkinter watches for us. Each time it
        # changes (typing, deleting, pasting), update_result() is called.
        self.password = tk.StringVar()
        self.password.trace_add("write", self.update_result)

        ttk.Label(frame, text="Type a password:").grid(
            row=2, column=0, columnspan=2, sticky="w"
        )
        self.entry = ttk.Entry(
            frame,
            textvariable=self.password,
            show=HIDDEN_CHARACTER,
            font=("Segoe UI", 12),
        )
        self.entry.grid(row=3, column=0, sticky="ew", pady=(4, 14))
        self.entry.focus()

        # No parentheses after toggle_password: we give the function to the
        # button, and the button calls it later, on each click.
        self.toggle_button = ttk.Button(
            frame, text="Show", width=8, command=self.toggle_password
        )
        self.toggle_button.grid(row=3, column=1, padx=(8, 0), pady=(4, 14))

        self.level_label = ttk.Label(frame, font=("Segoe UI", 14, "bold"))
        self.level_label.grid(row=4, column=0, columnspan=2, sticky="w")

        # A canvas is a drawing area. The bar is one rectangle drawn on it.
        self.bar = tk.Canvas(
            frame,
            width=CONTENT_WIDTH,
            height=BAR_HEIGHT,
            background=EMPTY_BAR_COLOR,
            highlightthickness=0,
        )
        self.bar.grid(row=5, column=0, columnspan=2, pady=(4, 14))
        self.bar_fill = self.bar.create_rectangle(0, 0, 0, BAR_HEIGHT, width=0)

        # One line of text for each rule, kept in a list to update them later.
        self.rule_labels = []
        for index in range(len(check_rules(""))):
            label = ttk.Label(frame)
            label.grid(row=6 + index, column=0, columnspan=2, sticky="w")
            self.rule_labels.append(label)

        ttk.Label(frame, text="Advice", font=("Segoe UI", 11, "bold")).grid(
            row=11, column=0, columnspan=2, sticky="w", pady=(14, 2)
        )
        # wraplength: the text goes to a new line when it reaches this width.
        self.advice_label = ttk.Label(frame, wraplength=CONTENT_WIDTH, justify="left")
        # sticky="nw" keeps the text at the top left (north-west) of its place.
        self.advice_label.grid(row=12, column=0, columnspan=2, sticky="nw")
        frame.rowconfigure(12, minsize=ADVICE_HEIGHT)

        # Column 0 takes the free space, so the password field is wide.
        frame.columnconfigure(0, weight=1)

        self.update_result()

    def toggle_password(self):
        """Show the password if it is hidden, hide it if it is visible."""
        if self.entry.cget("show") == HIDDEN_CHARACTER:
            # An empty "show" means: display the real characters.
            self.entry.config(show="")
            self.toggle_button.config(text="Hide")
        else:
            self.entry.config(show=HIDDEN_CHARACTER)
            self.toggle_button.config(text="Show")

    # tkinter sends extra information when the text changes. We do not need
    # it: "*_" accepts it and ignores it.
    def update_result(self, *_):
        """Check the password again and refresh everything on the screen."""
        password = self.password.get()
        result = evaluate_password(password)
        self.show_level(password, result)
        self.show_rules(password)
        self.show_advice(result["tips"])

    def show_level(self, password, result):
        """Display Weak, Medium or Strong, and draw the bar in its color."""
        if password == "":
            self.level_label.config(text="Strength: -", foreground=GREY)
            self.bar.coords(self.bar_fill, 0, 0, 0, BAR_HEIGHT)
            return

        level = simple_level(result["level"])
        color = LEVEL_COLORS[level]
        self.level_label.config(text=f"Strength: {level}", foreground=color)

        # The score goes from 0 to 100, so it is also a percentage of the bar.
        percent = max(result["score"], MIN_BAR_PERCENT)
        bar_width = CONTENT_WIDTH * percent / 100
        self.bar.coords(self.bar_fill, 0, 0, bar_width, BAR_HEIGHT)
        self.bar.itemconfig(self.bar_fill, fill=color)

    def show_rules(self, password):
        """Put a check mark in front of each rule the password respects."""
        # zip() walks through both lists together: label 1 with rule 1, etc.
        for label, (text, passed) in zip(self.rule_labels, check_rules(password)):
            if passed:
                label.config(text=f"\u2713  {text}", foreground=LEVEL_COLORS["Strong"])
            else:
                label.config(text=f"\u2717  {text}", foreground=GREY)

    def show_advice(self, tips):
        """Display the advice, one tip per line."""
        if tips:
            advice = "\n".join(f"\u2022 {tip}" for tip in tips)
        else:
            advice = "Great! This password passes all the checks."
        self.advice_label.config(text=advice)


def main():
    """Open the window and wait for the user."""
    root = tk.Tk()
    PasswordWindow(root)
    # mainloop() keeps the window open and reacts to the keyboard and mouse.
    # The program stops when the window is closed.
    root.mainloop()


# Start the window only when this file is run directly, not when a test
# imports it.
if __name__ == "__main__":
    main()
