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

## Features

The checks are:

1. **Length** — 8 characters is the minimum, 12 is good, 16 or more is great
2. **Uppercase** letter (A-Z)
3. **Lowercase** letter (a-z)
4. **Digit** (0-9)
5. **Symbol** (for example `!`, `?`, `#`, `@`)
6. A short built-in list of **very common passwords** (such as `password`, `123456`, `azerty`, `qwerty`)
7. **Repeated characters** in a row (such as `aaa`)
8. **Simple sequences** (such as `123`, `321`, `abc`, `cba`)

A password shorter than 8 characters, or a very common password, stays in the **Weak** level.

How the score is built (100 points in total):

| Check | Points |
|---|---|
| Length (8 / 12 / 16+ characters) | 10 / 20 / 30 |
| Uppercase, lowercase, digit, symbol | 10 each |
| Not a common password | 15 |
| No 3 repeated characters | 8 |
| No simple sequence | 7 |

## Privacy

- The password is **not saved** to a file.
- It is **not sent anywhere** (no internet, no account, no database).
- `getpass` hides it on the screen while you type.
- It only stays in the computer's memory during the check, then it is gone when the program ends.

Do not type a real password you use for an important account. You can test with a made-up example.

## How to run it (Windows 11)

1. Install Python if needed: https://www.python.org/downloads/  
   During setup, tick **Add python.exe to PATH**.
2. Download this folder (or clone this repository).
3. Open a terminal in the project folder (PowerShell or Command Prompt).
4. Run:

```bash
python password_checker.py
```

If `python` does not work, try:

```bash
py password_checker.py
```

5. Type an example password (you will not see the characters), then press Enter.
6. When asked, type `y` to test another password, or `n` to quit.

No extra libraries are required to **run** the program: it uses Python only (`getpass` is part of Python).

## How to run the tests

The tests check the analysis functions only. They do not ask you to type a password.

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

Il donne un **score sur 100** et un niveau (Weak / Medium / Strong / Very strong), plus des conseils. Les contrôles portent sur la longueur (8 minimum, 12 bien, 16 encore mieux), les majuscules, les minuscules, les chiffres, les symboles, une petite liste de mots de passe trop courants, les répétitions du type `aaa`, et les suites simples du type `123` ou `abc`.

Sur Windows 11 :

```bash
python password_checker.py
```

Si `python` ne fonctionne pas, essaie `py password_checker.py`.

Les tests (optionnels) se lancent avec `python -m pytest tests` après avoir installé pytest dans un environnement virtuel.

Ce projet a été réalisé pendant que j'apprenais le Python, **avec l'aide de Grok**.

**Ce que j'ai appris :** [à compléter par Mathis]
