# Advanced BMI Tracker — Oasis Infobyte SIP (Python Task 2)

## Overview
A production-ready Body Mass Index (BMI) calculator designed with a sleek, dark-mode/terminal aesthetic. It meets all **Advanced Tier** requirements by incorporating a persistent multi-user database, strict input validation, and real-time data visualization using `matplotlib`.

## Advanced Features Implemented
- **Terminal Aesthetic UI:** Custom-styled `tkinter` interface utilizing a dark theme with high-contrast accent colors.
- **Persistent Local Storage:** Employs `sqlite3` to maintain secure, local multi-user historical logs (`nexus_bmi_tracker.db`).
- **Telemetry Graphing:** Integrates `matplotlib` with a custom `dark_background` style to plot user-specific BMI trends against standard medical risk thresholds (Underweight, Overweight, Obese limits).
- **Error Handling & Validation:** Rejects invalid, non-numeric, or negative inputs with clear UI dialogs, and safely manages database read/write failures.

## Tech Stack
- **Language:** Python 3
- **GUI:** `tkinter`
- **Database:** `sqlite3`
- **Data Visualization:** `matplotlib`

## Execution
Ensure you have the required plotting library installed before running:
```bash
pip install matplotlib
python bmi_calculator.py