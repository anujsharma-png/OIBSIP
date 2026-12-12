# Nexus CyberChat (Task 5: Chat Application)

## Overview
A fully-featured, production-ready real-time messaging application. Built entirely on Python TCP sockets and multithreading, it implements a highly stylized Cyberpunk/Terminal Graphical User Interface using `tkinter`. This solution completes **100% of the Advanced Tier checklist**.

## Advanced Features Implemented
- **Multithreaded Server Engine:** A central `server.py` daemon asynchronously routes messages to unlimited active clients without blocking execution.
- **SQLite Database Architecture:** Automatic user registration, hashed password authentication (SHA-256), and permanent storage of all message logs per room in `nexus_chat.db`.
- **Dynamic Channels:** Clients can seamlessly jump between different logical namespaces/rooms (e.g., `GLOBAL_UPLINK`, `DEV_SEC_OPS`). Connecting to a room instantly pulls the latest 40 messages from local history.
- **Emoji Parser Engine:** Inline parser converts shortcodes like `:fire:`, `:hacker:`, and `:alert:` into native Unicode emojis upon transmission.
- **Focus Alerts:** App triggers a system bell notification if a new message arrives while the GUI window is minimized or out of focus.
- **Security & Transparency Document:** Network traffic is exchanged using standard JSON objects encoded in UTF-8. In this specific iteration, socket transport is unencrypted (no TLS/SSL layer), meaning packets can be monitored via Wireshark. Passwords, however, are strictly stored as one-way SHA-256 hashes.

## Folder Path
`OIBSIP/Python-Task5-ChatApplication/`

## Deployment Instructions
1. Initialize the backend server (creates the DB automatically):
   ```bash
   python server.py