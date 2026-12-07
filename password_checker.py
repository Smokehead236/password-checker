"""
Password Checker
----------------
A small local tool that estimates how strong a password is.

Privacy: the password is never saved to a file and never sent anywhere.
It only stays in memory while the program runs, then it is gone.
"""

import getpass

# A function is a named block of instructions you can reuse.
# You "call" it when you need it, instead of copying the same code.
# The text between triple quotes under the name is a docstring:
# it explains what the function does.

# Very common passwords (compared in lowercase, so "Password" is also caught).
COMMON_PASSWORDS = {
    "password",
    "password1",
    "123456",
    "12345678",
    "123456789",
    "123123",
    "111111",
    "000000",
    "azerty",
    "qwerty",
    "qwerty123",
    "abc123",
    "admin",
    "welcome",
    "iloveyou",
    "letmein",
    "monkey",
    "dragon",
    "sunshine",
    "motdepasse",
}

# Symbols we accept as "special characters".
SYMBOLS = "!@#$%^&*()-_=+[]{};:,.?/\\|<>~`\"'"

# How many points each successful check can add (the total is 100).
POINTS_LENGTH_OK = 10       # at least 8 characters
POINTS_LENGTH_GOOD = 20     # at least 12 characters
POINTS_LENGTH_GREAT = 30    # at least 16 characters
POINTS_UPPERCASE = 10
POINTS_LOWERCASE = 10
POINTS_DIGIT = 10
POINTS_SYMBOL = 10
POINTS_NOT_COMMON = 15
POINTS_NO_REPEAT = 8
POINTS_NO_SEQUENCE = 7

# A password shorter than 8 characters cannot go above this (stays Weak).
SHORT_PASSWORD_CAP = 39

# A very common password cannot go above this (stays Weak).
COMMON_PASSWORD_CAP = 15


def is_common_password(password):
    """Return True if the password is in the list of very common passwords."""
    # lower() turns "Password" into "password" so the case does not matter.
    return password.lower() in COMMON_PASSWORDS


def has_uppercase(password):
    """Return True if the password contains at least one uppercase letter (A-Z)."""
    for character in password:
        if character.isupper():
            return True
    return False


def has_lowercase(password):
    """Return True if the password contains at least one lowercase letter (a-z)."""
    for character in password:
        if character.islower():
            return True
    return False


def has_digit(password):
    """Return True if the password contains at least one digit (0-9)."""
    for character in password:
        if character.isdigit():
            return True
    return False


def has_symbol(password):
    """Return True if the password contains at least one symbol, such as ! ? # @."""
    for character in password:
        if character in SYMBOLS:
            return True
    return False


def has_repeated_characters(password):
    """Return True if the same character appears 3 times in a row (for example aaa)."""
    # We look at 3 characters at a time: positions 0-1-2, then 1-2-3, and so on.
    for index in range(len(password) - 2):
        if password[index] == password[index + 1] == password[index + 2]:
            return True
    return False


def has_simple_sequence(password):
    """Return True if there is a simple sequence like 123, 321, abc or cba."""
    text = password.lower()
    for index in range(len(text) - 2):
        first = text[index]
        second = text[index + 1]
        third = text[index + 2]
        # All three must be letters, or all three must be digits.
        letters = first.isalpha() and second.isalpha() and third.isalpha()
        digits = first.isdigit() and second.isdigit() and third.isdigit()
        if not (letters or digits):
            continue
        # ord() gives a number for a character: ord("b") is ord("a") + 1.
        step1 = ord(second) - ord(first)
        step2 = ord(third) - ord(second)
        # +1 means a rising sequence (abc, 123). -1 means a falling one (cba, 321).
        if step1 == step2 and step1 in (1, -1):
            return True
    return False


def length_points(password):
    """Return the points given for the password length (0, 10, 20 or 30)."""
    length = len(password)
    if length >= 16:
        return POINTS_LENGTH_GREAT
    if length >= 12:
        return POINTS_LENGTH_GOOD
    if length >= 8:
        return POINTS_LENGTH_OK
    return 0


def level_from_score(score):
    """Return a short English level name for a score out of 100."""
    if score >= 85:
        return "Very strong"
    if score >= 65:
        return "Strong"
    if score >= 40:
        return "Medium"
    return "Weak"


def evaluate_password(password):
    """Analyze a password and return a dictionary with score, level and tips.

    The password is not printed, saved or sent. This function only looks
    at a copy that already exists in memory.
    """
    tips = []
    score = 0

    if password == "":
        tips.append("Please enter a password.")
        return {"score": 0, "level": "Weak", "tips": tips}

    points = length_points(password)
    score += points
    length = len(password)
    if length < 8:
        tips.append("Use at least 8 characters. 12 is good, 16 or more is even better.")
    elif length < 12:
        tips.append("Good start. 12 characters is good, 16 or more is even better.")
    elif length < 16:
        tips.append("Nice length. 16 or more characters would make it even stronger.")

    if has_uppercase(password):
        score += POINTS_UPPERCASE
    else:
        tips.append("Add at least one uppercase letter (A-Z).")

    if has_lowercase(password):
        score += POINTS_LOWERCASE
    else:
        tips.append("Add at least one lowercase letter (a-z).")

    if has_digit(password):
        score += POINTS_DIGIT
    else:
        tips.append("Add at least one digit (0-9).")

    if has_symbol(password):
        score += POINTS_SYMBOL
    else:
        tips.append("Add at least one symbol, for example ! ? # @.")

    # The next bonuses are only given if the password is long enough.
    # A very short password should not get points just for "looking clean".
    if length >= 8:
        if is_common_password(password):
            tips.append(
                "This password is very common. Choose something unique, not a famous word."
            )
        else:
            score += POINTS_NOT_COMMON

        if has_repeated_characters(password):
            tips.append("Avoid 3 identical characters in a row, like aaa.")
        else:
            score += POINTS_NO_REPEAT

        if has_simple_sequence(password):
            tips.append("Avoid simple sequences like 123, 321, abc or cba.")
        else:
            score += POINTS_NO_SEQUENCE
    else:
        if is_common_password(password):
            tips.append(
                "This password is very common. Choose something unique, not a famous word."
            )
        if has_repeated_characters(password):
            tips.append("Avoid 3 identical characters in a row, like aaa.")
        if has_simple_sequence(password):
            tips.append("Avoid simple sequences like 123, 321, abc or cba.")

    if is_common_password(password):
        score = min(score, COMMON_PASSWORD_CAP)
    if length < 8:
        score = min(score, SHORT_PASSWORD_CAP)

    return {
        "score": score,
        "level": level_from_score(score),
        "tips": tips,
    }


def print_report(result):
    """Display the score, the level and the tips. The password itself is never shown."""
    print()
    print("Score:", result["score"], "/ 100")
    print("Level:", result["level"])
    if result["tips"]:
        print()
        print("Tips:")
        for tip in result["tips"]:
            print("-", tip)
    else:
        print()
        print("No extra tips: this password looks strong on all the checks.")
    print()


def ask_yes_no(question):
    """Ask a yes/no question. Return True for y or yes, False otherwise."""
    answer = input(question).strip().lower()
    return answer in ("y", "yes")


def main():
    """Run the password checker in a loop until the user decides to stop."""
    print("Password Checker (local only)")
    print("Your password is hidden as you type. Nothing is saved or sent.")
    print()

    while True:
        # getpass hides the characters, so someone looking at the screen
        # cannot read the password. It is still not saved or sent.
        password = getpass.getpass("Enter a password to test (it will stay hidden): ")
        result = evaluate_password(password)
        print_report(result)

        if not ask_yes_no("Would you like to test another password? (y/n) "):
            print("Goodbye.")
            break


# This means: "only start the program when this file is run directly".
# If another file imports these functions (for example the tests),
# main() will not start by itself.
if __name__ == "__main__":
    main()
