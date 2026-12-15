"""
Password Checker
----------------
A small local tool that estimates how strong a password is.

Privacy: the password is never saved to a file and never sent anywhere.
It only stays in memory while the program runs, then it is gone.
"""

import getpass
import sys

# A function is a named block of instructions you can reuse.
# You "call" it when you need it, instead of copying the same code.
# The text between triple quotes under the name is a docstring:
# it explains what the function does.

# Very common passwords (compared in lowercase, so "Password" is also caught).
# The list stays short on purpose: it is a sample, not a full dictionary.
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
    "football",
    "princess",
    "master",
    "shadow",
    "trustno1",
    "bonjour",
    "soleil",
    "coucou",
}

# People often swap letters for similar-looking characters ("p@ssw0rd").
# We translate those lookalikes before comparing with the list above.
# "1" and "!" are left alone so a password like "111111" is not rewritten.
LEET_TRANSLATION = str.maketrans(
    {
        "0": "o",
        "@": "a",
        "4": "a",
        "3": "e",
        "5": "s",
        "$": "s",
        "7": "t",
        "€": "e",
    }
)

# A common word counts as "inside" the password only from this length.
# Shorter pieces (like "abc") would match too often by accident.
MIN_COMMON_FRAGMENT = 5

# Same character typed many times, or the same small group copied ("abcabcabc").
REPEAT_BLOCK_MIN = 2
REPEAT_BLOCK_TIMES = 3

# One row of keys, in order. A "walk" is 4 keys in a row on the same row,
# left to right or right to left (qwerty, azerty, or the digits).
KEYBOARD_ROWS = (
    "qwertyuiop",
    "asdfghjkl",
    "zxcvbnm",
    "azertyuiop",
    "qsdfghjklm",
    "wxcvbn",
    "1234567890",
)
KEYBOARD_WALK_LENGTH = 4

# Each row, then the same row reversed, so "qwer" and "rewq" are both caught.
KEYBOARD_WALKS = []
for keyboard_row in KEYBOARD_ROWS:
    KEYBOARD_WALKS.append(keyboard_row)
    KEYBOARD_WALKS.append(keyboard_row[::-1])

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
# The same ceiling is used when the password is mostly a common word,
# or when it reuses too few different characters.
SHORT_PASSWORD_CAP = 39

# A very common password cannot go above this (stays Weak).
COMMON_PASSWORD_CAP = 15

# Only one kind of character (for example only lowercase) cannot reach Strong.
# 64 is still Medium: Strong starts at 65.
MEDIUM_SCORE_CAP = 64

# Share of the password that must be a common word before we force Weak.
MOSTLY_COMMON_RATIO = 0.5
ALMOST_ONLY_COMMON_RATIO = 0.8

# Below this share of different characters, a long password is still Weak.
LOW_DIVERSITY_RATIO = 0.34
LOW_DIVERSITY_UNIQUE = 3

# A real passphrase: several fairly long words, not "one two three four".
PASSPHRASE_MIN_LENGTH = 20
PASSPHRASE_MIN_WORDS = 4
PASSPHRASE_MIN_WORD_LENGTH = 4
PASSPHRASE_LONG_WORD = 6

# Terminal colors for the level name. They are used only when color is on.
LEVEL_COLORS = {
    "Weak": "31",
    "Medium": "33",
    "Strong": "32",
    "Very strong": "92",
}
RESET_COLOR = "\033[0m"

# Built once: the common list after the leetspeak translation.
NORMALIZED_COMMON = {item.lower().translate(LEET_TRANSLATION) for item in COMMON_PASSWORDS}


def normalize_password(password):
    """Return the password in lowercase, with lookalike characters simplified."""
    return password.lower().translate(LEET_TRANSLATION)


def is_common_password(password):
    """Return True if the password is in the list of very common passwords.

    Comparison ignores case. Lookalikes count too, so "p@ssw0rd" matches
    "password". The password itself is not stored.
    """
    if password.lower() in COMMON_PASSWORDS:
        return True
    return normalize_password(password) in NORMALIZED_COMMON


def longest_common_fragment(password):
    """Return the length of the longest common password found inside this one.

    "xxpasswordyy" is not the word "password", but it still contains it.
    Returns 0 when nothing from the list is hidden inside.
    """
    raw = password.lower()
    normalized = normalize_password(password)
    best = 0
    for common in COMMON_PASSWORDS:
        if len(common) < MIN_COMMON_FRAGMENT:
            continue
        if common in raw:
            best = max(best, len(common))
        simplified = common.translate(LEET_TRANSLATION)
        if len(simplified) >= MIN_COMMON_FRAGMENT and simplified in normalized:
            best = max(best, len(simplified))
    return best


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
    """Return True if the password contains a symbol, such as ! ? # @ or €.

    Spaces do not count: in a passphrase they separate words, they are not
    a symbol like ! or #.
    """
    for character in password:
        if character.isspace():
            continue
        # isalnum() is True for letters and digits, including accented letters.
        if not character.isalnum():
            return True
    return False


def has_repeated_characters(password):
    """Return True if the same character appears 3 times in a row (for example aaa)."""
    # We look at 3 characters at a time: positions 0-1-2, then 1-2-3, and so on.
    for index in range(len(password) - 2):
        if password[index] == password[index + 1] == password[index + 2]:
            return True
    return False


def has_repeated_block(password):
    """Return True if a group of characters is repeated 3 times (abcabcabc)."""
    text = password.lower()
    length = len(text)
    max_size = length // REPEAT_BLOCK_TIMES
    for size in range(REPEAT_BLOCK_MIN, max_size + 1):
        last_start = length - size * REPEAT_BLOCK_TIMES
        for index in range(last_start + 1):
            block = text[index:index + size]
            repeated = block * REPEAT_BLOCK_TIMES
            end = index + size * REPEAT_BLOCK_TIMES
            if text[index:end] == repeated:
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


def longest_keyboard_walk(password):
    """Return the length of the longest same-row key walk in the password.

    0 means there is no walk of 4 keys. 10 for "qwertyuiop".
    """
    text = password.lower()
    length = len(text)
    best = 0
    if length < KEYBOARD_WALK_LENGTH:
        return 0
    for row in KEYBOARD_WALKS:
        # Start from the longest possible chunk. The first hit on this row
        # is the longest walk on that row, so shorter chunks can be skipped.
        for size in range(length, KEYBOARD_WALK_LENGTH - 1, -1):
            if size <= best:
                break
            found = False
            for index in range(length - size + 1):
                if text[index:index + size] in row:
                    best = size
                    found = True
                    break
            if found:
                break
    return best


def has_keyboard_walk(password):
    """Return True if 4 keys in a row were typed on the same keyboard row.

    This catches walks like qwer, rewq, azer (AZERTY) or 0987, which are not
    always simple alphabet sequences.
    """
    return longest_keyboard_walk(password) >= KEYBOARD_WALK_LENGTH


def has_year(password):
    """Return True if a 4-digit year from 1900 to 2099 appears in the password."""
    for index in range(len(password) - 3):
        chunk = password[index:index + 4]
        if not chunk.isdigit():
            continue
        year = int(chunk)
        if 1900 <= year <= 2099:
            return True
    return False


def is_low_diversity(password):
    """Return True if the password reuses too few different characters."""
    length = len(password)
    if length < 8:
        return False
    unique = len({character.lower() for character in password})
    if unique <= LOW_DIVERSITY_UNIQUE:
        return True
    return (unique / length) < LOW_DIVERSITY_RATIO


def character_class_count(password):
    """Return how many kinds of characters are used (0 to 4)."""
    count = 0
    if has_uppercase(password):
        count += 1
    if has_lowercase(password):
        count += 1
    if has_digit(password):
        count += 1
    if has_symbol(password):
        count += 1
    return count


def is_quality_passphrase(password):
    """Return True if this looks like a long passphrase of real words.

    Example that qualifies: "correct horse battery staple".
    "one two three four" does not: the words are too short.
    """
    if len(password) < PASSPHRASE_MIN_LENGTH:
        return False
    words = []
    for part in password.split():
        if len(part) >= PASSPHRASE_MIN_WORD_LENGTH and part.isalpha():
            words.append(part)
    if len(words) < PASSPHRASE_MIN_WORDS:
        return False
    longest = 0
    for word in words:
        if len(word) > longest:
            longest = len(word)
    return longest >= PASSPHRASE_LONG_WORD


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


def apply_score_caps(
    score,
    length,
    exact_common,
    overlap,
    low_diversity,
    long_walk,
    single_class,
    passphrase,
):
    """Lower the score when a password would otherwise look too strong.

    Caps only go down, never up. A common password stays Weak even if it
    is long enough to collect other points.
    """
    if length < 8:
        score = min(score, SHORT_PASSWORD_CAP)
    if exact_common or overlap >= ALMOST_ONLY_COMMON_RATIO:
        score = min(score, COMMON_PASSWORD_CAP)
    elif overlap >= MOSTLY_COMMON_RATIO or low_diversity or long_walk:
        score = min(score, SHORT_PASSWORD_CAP)
    # A long passphrase of uncommon words may use only lowercase on purpose.
    if single_class and not passphrase and length >= 8:
        score = min(score, MEDIUM_SCORE_CAP)
    return score


def evaluate_password(password):
    """Analyze a password and return a dictionary with score, level and tips.

    The password is not printed, saved or sent. This function only looks
    at a copy that already exists in memory. The returned tips never repeat
    the password.
    """
    tips = []
    score = 0

    if password == "":
        tips.append("Please enter a password.")
        return {"score": 0, "level": "Weak", "tips": tips}

    length = len(password)
    long_enough = length >= 8
    score += length_points(password)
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

    # A long passphrase does not need a symbol like ! just because the
    # words are separated by spaces. Those points replace the symbol points.
    passphrase = is_quality_passphrase(password)
    if has_symbol(password) or passphrase:
        score += POINTS_SYMBOL
    else:
        tips.append("Add at least one symbol, for example ! ? # @.")

    exact_common = is_common_password(password)
    overlap = 0.0
    if not exact_common and length:
        fragment = longest_common_fragment(password)
        if fragment:
            overlap = fragment / length

    # The tips name the problem without repeating the password.
    if exact_common:
        tips.append("This is a very common choice. Choose something unique, not a famous word.")
    elif overlap > 0:
        tips.append(
            "This contains a very common word. Choose something unique, not a famous word."
        )
    elif long_enough:
        score += POINTS_NOT_COMMON

    if has_repeated_characters(password):
        tips.append("Avoid 3 identical characters in a row, like aaa.")
    elif has_repeated_block(password):
        tips.append("Avoid repeating the same group of characters, like abcabcabc.")
    elif long_enough:
        score += POINTS_NO_REPEAT

    sequence = has_simple_sequence(password)
    walk_length = longest_keyboard_walk(password)
    keyboard_walk = walk_length >= KEYBOARD_WALK_LENGTH
    year = has_year(password)
    if sequence:
        tips.append("Avoid simple sequences like 123, 321, abc or cba.")
    if keyboard_walk:
        tips.append("Avoid keyboard walks like qwer, azerty, 1234 or 0987.")
    if year:
        tips.append("Avoid a year such as 1990 or 2024. Years are easy to guess.")
    if long_enough and not sequence and not keyboard_walk and not year:
        score += POINTS_NO_SEQUENCE

    low_diversity = is_low_diversity(password)
    if low_diversity:
        tips.append(
            "Use more different characters. Repeating a tiny set, like aaaaaaaa, is easy to guess."
        )

    single_class = character_class_count(password) <= 1
    # A walk that covers half the password (the whole word is "qwertyuiop...")
    # should not be saved by the other points.
    long_walk = length > 0 and (walk_length / length) >= MOSTLY_COMMON_RATIO
    score = apply_score_caps(
        score,
        length,
        exact_common,
        overlap,
        low_diversity,
        long_walk,
        single_class,
        passphrase,
    )

    return {
        "score": score,
        "level": level_from_score(score),
        "tips": tips,
    }


def score_bar(score, width=10):
    """Return a small text bar such as [########--] for a score out of 100."""
    score = max(0, min(100, score))
    filled = min(width, (score * width + 50) // 100)
    return "[" + ("#" * filled) + ("-" * (width - filled)) + "]"


def paint(text, color_code, enabled):
    """Wrap text in a terminal color, or return it unchanged when color is off."""
    if not enabled:
        return text
    return f"\033[{color_code}m{text}{RESET_COLOR}"


def format_report(result, color=False):
    """Build the text report. The password itself is never included."""
    level = result["level"]
    level_text = paint(level, LEVEL_COLORS[level], color)
    lines = [
        "",
        f"Score: {result['score']} / 100  {score_bar(result['score'])}",
        f"Level: {level_text}",
        "",
    ]
    if result["tips"]:
        lines.append("Tips:")
        for tip in result["tips"]:
            lines.append(f"- {tip}")
    else:
        lines.append("No extra tips: this password looks strong on all the checks.")
    lines.append("")
    return "\n".join(lines)


def print_report(result):
    """Display the score, the level and the tips. The password itself is never shown."""
    # isatty() is False when the output is redirected to a file. Colors are
    # then left off so the file does not fill up with invisible color codes.
    print(format_report(result, color=sys.stdout.isatty()), end="")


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
