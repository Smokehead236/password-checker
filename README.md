# Password Checker

A small Python program that estimates how strong a password is, **on your computer only**.

This project was built while I was learning Python, **with help from Grok**.

---

## What it does

The program asks for a password (the characters stay hidden as you type), then it shows:

- a **score out of 100**
- a **level**: Weak, Medium, Strong, or Very strong
- clear **tips** to make the password stronger

You can then test another password, or quit.

There are two versions, which use the same checks:

- `password_checker_gui.py`: a **desktop window** with a password field, a Show / Hide button, a colored strength bar (Weak, Medium or Strong) and advice that updates as you type
- `password_checker.py`: the **terminal** version, which also shows the score

In the window, "Very strong" is simply shown as **Strong**.

## Features

The checks are:

1. **Length** — 8 characters is the minimum, 12 is good, 16 or more is great
2. **Uppercase** letter (A-Z)
3. **Lowercase** letter (a-z)
4. **Digit** (0-9)
5. **Symbol** (for example `!`, `?`, `#`, `@`)
6. A short built-in list of **very common passwords** (such as `password`, `123456`, `azerty`, `qwerty`, `bonjour`)
7. **Lookalikes** of those passwords (`p@ssw0rd` is treated like `password`) and common words **hidden inside** a longer password (`xxpasswordyy`)
8. **Repeated characters** in a row (such as `aaa`) and **repeated groups** (such as `abcabcabc`)
9. **Simple sequences** (such as `123`, `321`, `abc`, `cba`)
10. **Keyboard walks** of 4 keys on one row (`qwer`, `azer` on AZERTY, `0987`). A walk that covers half the password or more stays **Weak**
11. A **year** such as `1990` or `2024`
12. **Too few different characters** (such as `aaaaaaaaaaaaaaaa`)
13. A password that uses **only one kind** of character stays at most **Medium**, unless it is a long passphrase

A password shorter than 8 characters, a very common password, a password that is mostly a common word, a password that reuses too few characters, or a keyboard walk that covers half of it, stays in the **Weak** level.

A long passphrase such as `correct horse battery staple` does not need a symbol like `!`. The spaces only separate the words. The words still need to be uncommon, and at least one of them should be 6 letters or more.

How the score is built (100 points in total):

| Check | Points |
|---|---|
| Length (8 / 12 / 16+ characters) | 10 / 20 / 30 |
| Uppercase, lowercase, digit, symbol | 10 each |
| Not a common password (including lookalikes and hidden common words) | 15 |
| No 3 repeated characters, and no repeated group | 8 |
| No simple sequence, keyboard walk, or year | 7 |

A long passphrase of 4 real words (20 characters or more, with one word of 6 letters or more) receives the symbol points even when it has no `!` or `#`.

## Privacy

- The password is **not saved** to a file.
- It is **not sent anywhere** (no internet, no account, no database).
- It is hidden on the screen while you type. In the window, it is visible only if you click **Show**.
- It only stays in the computer's memory during the check, then it is gone when the program ends.

Do not type a real password you use for an important account. You can test with a made-up example.

## How to run it (Windows 11)

1. Install Python if needed: https://www.python.org/downloads/  
   During setup, tick **Add python.exe to PATH**.
2. Download this folder (or clone this repository).
3. Open a terminal in the project folder (PowerShell or Command Prompt).
4. Open the window:

```bash
python password_checker_gui.py
```

Or use the terminal version:

```bash
python password_checker.py
```

If `python` does not work, replace it with `py`.

5. Type an example password. In the window, the result updates as you type. In the terminal, you will not see the characters: press Enter to get the result.
6. Close the window to quit. In the terminal, type `y` to test another password, or `n` to quit.

Keep both `.py` files in the same folder: the window uses the checks written in `password_checker.py`.

No extra libraries are required to **run** the program: it uses Python only (`tkinter` and `getpass` are included with Python on Windows).

## How to run the tests

The tests check the analysis functions and the window (it stays hidden). They do not ask you to type a password.

1. Create a virtual environment and install [pytest](https://pytest.org/) (only needed for tests):

```bash
python -m venv .venv
.venv\Scripts\activate
pip install pytest
```

2. From the project folder, run:

```bash
python -m pytest tests
```

## What I learned

**[to be completed by Mathis — for example: functions, docstrings, `getpass`, `if __name__ == "__main__"`, a score out of 100, and the idea of checking a password without ever storing it]**

## License

This project is licensed under the **MIT License**. See the `LICENSE` file.

Copyright (c) 2026 Mathis BABOULENE

## For GitHub (when you agree to create the repository)

Nothing has been published yet. Suggested details:

- **Repository name:** `password-checker`
- **Description:** A small local Python tool that estimates password strength. Nothing is saved or sent.
- **Visibility:** public, if you want recruiters to see it.
- **Topics:** `python`, `beginner`, `cybersecurity`, `password`, `password-strength`, `privacy`, `education`, `security-awareness`

---

## En français

Petit programme Python qui estime la force d'un mot de passe, **uniquement en local**. Rien n'est enregistré, rien n'est envoyé. Le mot de passe reste caché pendant la saisie.

Il donne un **score sur 100** et un niveau (Weak / Medium / Strong / Very strong), plus des conseils. Les contrôles portent sur la longueur (8 minimum, 12 bien, 16 encore mieux), les majuscules, les minuscules, les chiffres, les symboles (y compris `€`), une petite liste de mots de passe trop courants — aussi quand ils sont déguisés (`p@ssw0rd`) ou cachés dans un mot plus long — les répétitions du type `aaa` ou `abcabcabc`, les suites simples du type `123` ou `abc`, les chemins de clavier du type `qwer`, `azer` ou `0987` (un chemin qui couvre la moitié du mot de passe reste faible), les années du type `1990` ou `2024`, et un mot de passe qui répète trop peu de caractères différents.

Un mot de passe trop court, trop courant, ou trop répétitif reste **Weak**. Un mot de passe d'un seul type de caractère (par exemple uniquement des minuscules) ne dépasse pas **Medium**, sauf s'il s'agit d'une vraie passphrase : quatre mots assez longs, comme `correct horse battery staple`. Dans ce cas, les espaces ne sont pas un symbole, mais la passphrase obtient quand même les points du symbole.

Sur Windows 11, pour ouvrir la fenêtre (champ de mot de passe, bouton Show / Hide, barre colorée et conseils) :

```bash
python password_checker_gui.py
```

Pour la version terminal :

```bash
python password_checker.py
```

Si `python` ne fonctionne pas, remplace-le par `py`. Garde les deux fichiers `.py` dans le même dossier.

Les tests (optionnels) se lancent avec `python -m pytest tests` après avoir installé pytest dans un environnement virtuel.

Ce projet a été réalisé pendant que j'apprenais le Python, **avec l'aide de Grok**.
