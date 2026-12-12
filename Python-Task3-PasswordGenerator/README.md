# Secure Password Generator — Oasis Infobyte SIP (Python Task 3)

## Overview
A high-security, cyberpunk-themed desktop password generator built using Python's `tkinter` and the cryptographically secure `secrets` module. It enforces strict security rules and fulfills all requirements of the **Advanced Tier**.

## Advanced Features Implemented
- **Cryptographic Generation:** Uses `secrets.choice` and `secrets.SystemRandom().shuffle()` to generate mathematically secure keys, avoiding the predictable `random` module.
- **Rule Enforcement:** Dynamically guarantees that at least one character from every selected type (Uppercase, Lowercase, Numbers, Symbols) is present in the final password.
- **Ambiguity Filter:** Optional toggle removes visually confusing characters (`I, l, O, 0, 1`) to ensure typed passwords are error-free.
- **Live Diagnostics & Auto-Copy:** Real-time strength analyzer grades the key length and complexity. The final key is instantly copied to the OS clipboard via `pyperclip`.
- **Session Telemetry:** Tracks the 5 most recently generated passwords within the active session (purged automatically upon exit for security).

## Tech Stack
- **Language:** Python 3
- **GUI:** `tkinter`
- **Crypto Engine:** `secrets`, `string`
- **System Integration:** `pyperclip`

## Execution Instructions
Ensure the clipboard library is installed before launching the terminal interface:
```bash
pip install pyperclip
python password_generator.py