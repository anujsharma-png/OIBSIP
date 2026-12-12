import os
import socket
import threading
import json
import sqlite3
import hashlib
from contextlib import contextmanager
from datetime import datetime


HOST = "127.0.0.1"
PORT = 8888
DB_NAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "nexus_chat.db")

clients = {}
clients_lock = threading.Lock()


@contextmanager
def get_db():
    conn = sqlite3.connect(DB_NAME, timeout=10.0)
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def init_db():
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password TEXT)"
        )
        cursor.execute(
            "CREATE TABLE IF NOT EXISTS messages "
            "(id INTEGER PRIMARY KEY AUTOINCREMENT, room TEXT, sender TEXT, "
            "message TEXT, timestamp TEXT)"
        )
        conn.commit()


def hash_pw(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def send_json(conn, payload, send_lock=None):
    data = json.dumps(payload).encode("utf-8") + b"\n"
    if send_lock is not None:
        with send_lock:
            conn.sendall(data)
    else:
        conn.sendall(data)


def handle_client(conn, addr):
    print(f"[+] INCOMING CONNECTION: {addr}")
    username = None
    current_room = "GLOBAL_UPLINK"
    conn_lock = threading.Lock()
    buffer = b""

    try:
        while True:
            data = conn.recv(4096)
            if not data:
                break

            buffer += data
            while b"\n" in buffer:
                frame, buffer = buffer.split(b"\n", 1)
                if not frame:
                    continue

                try:
                    req = json.loads(frame.decode("utf-8"))
                except (json.JSONDecodeError, UnicodeDecodeError) as exc:
                    print(f"[-] INVALID FRAME {addr}: {exc}")
                    continue

                if not isinstance(req, dict):
                    continue

                action = req.get("action")

                if action == "register":
                    raw_u = req.get("user")
                    raw_p = req.get("pass")
                    u = raw_u.strip() if isinstance(raw_u, str) else ""
                    p = raw_p.strip() if isinstance(raw_p, str) else ""
                    if not u or not p:
                        send_json(conn, {
                            "action": "auth_reply",
                            "status": "error",
                            "msg": "USER_ID AND ACCESS CODE ARE REQUIRED.",
                        }, conn_lock)
                        continue
                    try:
                        with get_db() as db:
                            db.execute(
                                "INSERT INTO users (username, password) VALUES (?, ?)",
                                (u, hash_pw(p)),
                            )
                        send_json(conn, {
                            "action": "auth_reply",
                            "status": "success",
                            "msg": "REGISTRATION SUCCESSFUL. PROCEED TO LOGIN.",
                        }, conn_lock)
                    except sqlite3.IntegrityError:
                        send_json(conn, {
                            "action": "auth_reply",
                            "status": "error",
                            "msg": "USER_ID ALREADY EXISTS.",
                        }, conn_lock)

                elif action == "login":
                    raw_u = req.get("user")
                    raw_p = req.get("pass")
                    u = raw_u.strip() if isinstance(raw_u, str) else ""
                    p = raw_p.strip() if isinstance(raw_p, str) else ""
                    if not u or not p:
                        send_json(conn, {
                            "action": "auth_reply",
                            "status": "error",
                            "msg": "USER_ID AND ACCESS CODE ARE REQUIRED.",
                        }, conn_lock)
                        continue

                    with get_db() as db:
                        res = db.execute(
                            "SELECT * FROM users WHERE username=? AND password=?",
                            (u, hash_pw(p)),
                        ).fetchone()

                    if res:
                        username = u
                        with clients_lock:
                            clients[conn] = {
                                "user": username,
                                "room": current_room,
                                "lock": conn_lock,
                            }
                        send_json(conn, {
                            "action": "auth_reply",
                            "status": "success",
                            "user": username,
                        }, conn_lock)
                    else:
                        send_json(conn, {
                            "action": "auth_reply",
                            "status": "error",
                            "msg": "AUTHENTICATION FAILED.",
                        }, conn_lock)

                elif action == "join":
                    if username is None:
                        send_json(conn, {
                            "action": "auth_reply",
                            "status": "error",
                            "msg": "LOGIN REQUIRED.",
                        }, conn_lock)
                        continue

                    raw_room = req.get("room")
                    if not isinstance(raw_room, str) or not raw_room.strip():
                        continue
                    current_room = raw_room.strip()
                    with clients_lock:
                        if conn in clients:
                            clients[conn]["room"] = current_room

                    with get_db() as db:
                        hist = db.execute(
                            "SELECT sender, message, timestamp FROM messages "
                            "WHERE room=? ORDER BY id DESC LIMIT 40",
                            (current_room,),
                        ).fetchall()

                    hist.reverse()
                    send_json(conn, {"action": "history", "messages": hist}, conn_lock)

                elif action == "send":
                    if username is None:
                        continue

                    raw_msg = req.get("msg")
                    if not isinstance(raw_msg, str):
                        continue
                    msg = raw_msg.strip()
                    if not msg:
                        continue

                    ts = datetime.now().strftime("%H:%M:%S")
                    with get_db() as db:
                        db.execute(
                            "INSERT INTO messages "
                            "(room, sender, message, timestamp) VALUES (?, ?, ?, ?)",
                            (current_room, username, msg, ts),
                        )

                    broadcast_payload = {
                        "action": "receive",
                        "room": current_room,
                        "sender": username,
                        "msg": msg,
                        "timestamp": ts,
                    }
                    with clients_lock:
                        targets = [
                            (c, info["lock"])
                            for c, info in clients.items()
                            if info["room"] == current_room
                        ]

                    failed = []
                    for c, lock in targets:
                        try:
                            send_json(c, broadcast_payload, lock)
                        except OSError:
                            failed.append(c)

                    if failed:
                        with clients_lock:
                            for c in failed:
                                clients.pop(c, None)

    except Exception as exc:
        print(f"[-] CONNECTION LOST {addr}: {exc}")
    finally:
        with clients_lock:
            clients.pop(conn, None)
        try:
            conn.close()
        except OSError:
            pass


def start_server():
    init_db()
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()
    print(f"[*] NEXUS SERVER ONLINE ON {HOST}:{PORT}")
    print("[*] WAITING FOR OPERATIVES...")

    try:
        while True:
            conn, addr = server.accept()
            threading.Thread(
                target=handle_client,
                args=(conn, addr),
                daemon=True,
            ).start()
    except KeyboardInterrupt:
        print("\n[*] SHUTTING DOWN NEXUS SERVER...")
    finally:
        server.close()


if __name__ == "__main__":
    start_server()
