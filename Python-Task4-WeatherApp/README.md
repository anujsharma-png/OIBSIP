# Secure Weather Terminal — Oasis Infobyte SIP (Python Task 4)

## Overview
An advanced, cyberpunk-themed Meteorological Terminal built in Python. This project completely fulfills the **Advanced Tier** checklist for Task 4, providing real-time data fetching, live icons, multi-day forecasting, and IP-based auto-location capabilities.

## Advanced Features Implemented
- **IP Auto-Location (Bonus Task):** Integrates the `ipinfo.io` API to automatically detect the user's city via IP address and load local weather in one click.
- **Dynamic Icons:** Downloads current weather icons directly from OpenWeatherMap servers on the fly and renders them in the GUI using `PIL` (Pillow).
- **5-Day Forecast Panel:** Automatically parses JSON arrays to extract and display 5-day / 3-hour interval predictions cleanly in a responsive horizontal grid.
- **Unit Toggle:** Instantly switches between Metric (Celsius, m/s) and Imperial (Fahrenheit, mph) data via dynamic API requerying.
- **In-App Error Handling:** All network, API key, and typo errors are safely trapped and displayed as native `messagebox` alerts, ensuring the terminal never crashes.

## Tech Stack
- **Language:** Python 3
- **GUI Engine:** `tkinter`
- **Image Processing:** `Pillow`
- **Network Protocol:** `requests`
- **APIs Used:** OpenWeatherMap, ipinfo.io

## Execution Instructions
Install the required image and network dependencies:
```bash
pip install requests pillow