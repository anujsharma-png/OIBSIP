# Advanced Voice Assistant — Oasis Infobyte SIP (Python Task 1)

## Overview
A production-grade, object-oriented Voice Assistant capable of natural language intent parsing, background multi-threading, and API integration. This project fulfills all requirements of the **Advanced Tier**.

## Advanced Features Implemented
- **Intent Parsing:** Dynamically extracts cities for weather and time integers for reminders.
- **Asynchronous Reminders:** Uses Python's `threading` module to run timers in the background without blocking the main listening loop.
- **Live Weather Data:** Integrates the OpenWeatherMap API for real-time meteorological reports.
- **SMTP Email Integration:** Can dispatch automated emails using `smtplib`.
- **Dynamic Knowledge Base:** Loads custom commands from a local `custom_commands.json` file, allowing users to expand the assistant's vocabulary without altering the core Python script.

## Tech Stack
- `SpeechRecognition`, `pyttsx3`, `requests`, `smtplib`, `threading`, `json`

## Privacy Consideration
**Data Handling:** Audio captured via the local microphone is transmitted securely to Google's speech recognition API solely for text transcription. No audio recordings, logs, or transcripts are persistently stored on the local disk. Personal API keys and credentials must be supplied via local variables and are never transmitted outside their respective official endpoints.

## Execution
```bash
pip install SpeechRecognition pyttsx3 requests pyaudio
python assistant.py