import tkinter as tk
from tkinter import messagebox, ttk
import socket
import threading
import json
import queue

# ================= CONFIG =================
HOST = '127.0.0.1'
PORT = 8888
EMOJIS = {":smile:": "😊", ":fire:": "🔥", ":skull:": "💀", ":hacker:": "👨‍💻", ":alert:": "🚨", ":check:": "✅"}
# ==========================================

class CyberChatTerminal:
    def __init__(self, root):
        self.root = root
        self.root.title("NEXUS CHAT TERMINAL")
        self.root.geometry("600x650")

        # Cyberpunk Theme Colors
        self.bg_main = "#050508"
        self.bg_alt = "#121218"
        self.fg_neon = "#00ffcc"
        self.fg_alert = "#ff003c"
        self.text_color = "#e0e0e0"

        self.root.configure(bg=self.bg_main)

        self.connected = False
        self.running = True
        self.username = None
        self.pending_username = None
        self.current_room = "GLOBAL_UPLINK"
        self.ui_queue = queue.Queue()

        self.conn = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            self.conn.connect((HOST, PORT))
            self.connected = True
        except OSError:
            self.root.withdraw()
            messagebox.showerror("CRITICAL ERROR", "CONNECTION REFUSED. IS THE SERVER RUNNING?")
            try:
                self.conn.close()
            except OSError:
                pass
            self.running = False
            self.root.destroy()
            return

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self._build_auth_ui()
        self.root.after(50, self._process_ui_queue)
        threading.Thread(target=self.receive_data, daemon=True).start()

    def on_close(self):
        self.running = False
        try:
            self.conn.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        try:
            self.conn.close()
        except OSError:
            pass
        if self.root.winfo_exists():
            self.root.destroy()

    def _build_auth_ui(self):
        self.auth_frame = tk.Frame(self.root, bg=self.bg_main, pady=100)
        self.auth_frame.pack(fill="both", expand=True)

        tk.Label(self.auth_frame, text="[ AUTHENTICATION GATEWAY ]", font=("Courier", 18, "bold"), bg=self.bg_main, fg=self.fg_neon).pack(pady=20)

        tk.Label(self.auth_frame, text="OPERATIVE ID:", bg=self.bg_main, fg=self.text_color, font=("Courier", 10)).pack()
        self.user_entry = tk.Entry(self.auth_frame, font=("Courier", 12, "bold"), bg=self.bg_alt, fg=self.fg_neon, insertbackground=self.fg_neon, justify="center")
        self.user_entry.pack(pady=5, ipady=5)

        tk.Label(self.auth_frame, text="ACCESS CODE:", bg=self.bg_main, fg=self.text_color, font=("Courier", 10)).pack(pady=(10, 0))
        self.pass_entry = tk.Entry(self.auth_frame, show="*", font=("Courier", 12), bg=self.bg_alt, fg=self.fg_alert, insertbackground=self.fg_alert, justify="center")
        self.pass_entry.pack(pady=5, ipady=5)
        self.pass_entry.bind("<Return>", lambda _event: self.login())

        btn_frame = tk.Frame(self.auth_frame, bg=self.bg_main)
        btn_frame.pack(pady=30)

        tk.Button(btn_frame, text="LOGIN", font=("Courier", 12, "bold"), bg=self.bg_alt, fg=self.fg_neon, bd=1, command=self.login).pack(side="left", padx=10, ipadx=10)
        tk.Button(btn_frame, text="REGISTER", font=("Courier", 12, "bold"), bg=self.bg_alt, fg=self.fg_alert, bd=1, command=self.register).pack(side="left", padx=10, ipadx=10)

    def _build_chat_ui(self):
        if hasattr(self, "chat_area"):
            return
        if hasattr(self, "auth_frame") and self.auth_frame.winfo_exists():
            self.auth_frame.destroy()

        # Header
        top_frame = tk.Frame(self.root, bg=self.bg_alt, pady=10, bd=1, relief="ridge")
        top_frame.pack(fill="x")

        tk.Label(top_frame, text="CHANNEL:", bg=self.bg_alt, fg=self.text_color, font=("Courier", 10, "bold")).pack(side="left", padx=10)

        self.room_var = tk.StringVar(value="GLOBAL_UPLINK")
        rooms = ["GLOBAL_UPLINK", "DEV_SEC_OPS", "OFF_TOPIC_LOUNGE"]

        self.room_cb = ttk.Combobox(top_frame, textvariable=self.room_var, values=rooms, state="readonly", font=("Courier", 10))
        self.room_cb.pack(side="left", padx=5)
        self.room_cb.bind("<<ComboboxSelected>>", self.join_room)

        tk.Label(top_frame, text=f"LOGGED IN AS: {self.username}", bg=self.bg_alt, fg=self.fg_neon, font=("Courier", 10, "bold")).pack(side="right", padx=15)

        # Chat Display
        self.chat_area = tk.Text(self.root, state='disabled', bg=self.bg_main, fg=self.text_color, font=("Courier", 11), wrap="word", bd=0, padx=10, pady=10)
        self.chat_area.pack(expand=True, fill="both")

        # Formatting Tags for Chat
        self.chat_area.tag_config('timestamp', foreground="#555555")
        self.chat_area.tag_config('sender', foreground=self.fg_neon, font=("Courier", 11, "bold"))
        self.chat_area.tag_config('message', foreground=self.text_color)

        # Input Area
        bottom_frame = tk.Frame(self.root, bg=self.bg_alt, pady=10, padx=10, bd=1, relief="ridge")
        bottom_frame.pack(fill="x")

        self.msg_entry = tk.Entry(bottom_frame, font=("Courier", 12), bg=self.bg_main, fg=self.fg_neon, insertbackground=self.fg_neon, bd=1)
        self.msg_entry.pack(side="left", expand=True, fill="x", padx=(0, 10), ipady=5)
        self.msg_entry.bind("<Return>", lambda _event: self.send_message())

        tk.Button(bottom_frame, text="TRANSMIT", font=("Courier", 10, "bold"), bg=self.bg_main, fg=self.fg_alert, bd=1, command=self.send_message).pack(side="right", ipadx=5, ipady=3)

        self.join_room()

    def send_req(self, req):
        try:
            self.conn.sendall(json.dumps(req).encode("utf-8") + b"\n")
            return True
        except (BrokenPipeError, ConnectionResetError, OSError):
            if self.running:
                messagebox.showerror("CONNECTION ERROR", "LOST CONNECTION TO THE SERVER.")
            return False

    def login(self):
        u, p = self.user_entry.get().strip(), self.pass_entry.get().strip()
        if not u or not p:
            messagebox.showwarning("INPUT ERROR", "OPERATIVE ID AND ACCESS CODE ARE REQUIRED.")
            return
        self.pending_username = u
        self.send_req({"action": "login", "user": u, "pass": p})

    def register(self):
        u, p = self.user_entry.get().strip(), self.pass_entry.get().strip()
        if not u or not p:
            messagebox.showwarning("INPUT ERROR", "OPERATIVE ID AND ACCESS CODE ARE REQUIRED.")
            return
        self.send_req({"action": "register", "user": u, "pass": p})

    def join_room(self, _event=None):
        self.chat_area.config(state='normal')
        self.chat_area.delete(1.0, tk.END)
        self.chat_area.config(state='disabled')
        self.current_room = self.room_var.get()
        self.send_req({"action": "join", "room": self.current_room})

    def append_message(self, ts, sender, msg):
        if not hasattr(self, "chat_area") or not self.chat_area.winfo_exists():
            return
        self.chat_area.config(state='normal')
        self.chat_area.insert(tk.END, f"[{ts}] ", 'timestamp')
        self.chat_area.insert(tk.END, f"{sender}: ", 'sender')
        self.chat_area.insert(tk.END, f"{msg}\n", 'message')
        self.chat_area.config(state='disabled')
        self.chat_area.see(tk.END)

        # In-app alert if window loses focus (executed safely on the main Tk thread)
        if self.root.focus_get() is None:
            self.root.bell()

    def send_message(self):
        msg = self.msg_entry.get().strip()
        if not msg:
            return

        for code, emoji in EMOJIS.items():
            msg = msg.replace(code, emoji)

        if self.send_req({"action": "send", "msg": msg}):
            self.msg_entry.delete(0, tk.END)

    def _schedule_ui(self, callback, *args):
        if self.running:
            self.ui_queue.put((callback, args))

    def _process_ui_queue(self):
        if not self.running or not self.root.winfo_exists():
            return
        while True:
            try:
                callback, args = self.ui_queue.get_nowait()
            except queue.Empty:
                break
            callback(*args)
        if self.running and self.root.winfo_exists():
            self.root.after(50, self._process_ui_queue)

    def _handle_disconnect(self):
        if self.running:
            self.running = False
            messagebox.showerror("CONNECTION ERROR", "DISCONNECTED FROM THE SERVER.")

    def receive_data(self):
        buffer = b""
        while self.running:
            try:
                data = self.conn.recv(4096)
                if not data:
                    self._schedule_ui(self._handle_disconnect)
                    break
                buffer += data
                while b"\n" in buffer:
                    frame, buffer = buffer.split(b"\n", 1)
                    if not frame:
                        continue
                    try:
                        req = json.loads(frame.decode("utf-8"))
                    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
                        print(f"Ignored malformed frame: {exc}")
                        continue
                    if isinstance(req, dict):
                        self.handle_server_message(req)
            except OSError as exc:
                if self.running:
                    print(f"Disconnected from server: {exc}")
                    self._schedule_ui(self._handle_disconnect)
                break
            except Exception as exc:
                print(f"Unexpected receive error: {exc}")
                self._schedule_ui(self._handle_disconnect)
                break

    def handle_server_message(self, req):
        action = req.get("action")

        if action == "auth_reply":
            if req.get("status") == "success" and "msg" not in req:
                self.username = req.get("user") or self.pending_username
                self._schedule_ui(self._build_chat_ui)
            elif "msg" in req:
                self._schedule_ui(messagebox.showinfo, "SYSTEM", req["msg"])
            elif req.get("status") == "error":
                self._schedule_ui(messagebox.showerror, "AUTH ERROR", "AUTHENTICATION FAILED.")

        elif action == "history":
            messages = list(req.get("messages", []))
            self._schedule_ui(self.apply_history, messages)

        elif action == "receive":
            if req.get("room") == self.current_room:
                self._schedule_ui(
                    self.append_message,
                    req.get("timestamp", ""),
                    req.get("sender", "UNKNOWN"),
                    req.get("msg", ""),
                )

    def apply_history(self, messages):
        if not hasattr(self, "chat_area") or not self.chat_area.winfo_exists():
            return
        self.chat_area.config(state='normal')
        self.chat_area.delete(1.0, tk.END)
        for sender, msg, ts in messages:
            self.chat_area.insert(tk.END, f"[{ts}] ", 'timestamp')
            self.chat_area.insert(tk.END, f"{sender}: ", 'sender')
            self.chat_area.insert(tk.END, f"{msg}\n", 'message')
        self.chat_area.config(state='disabled')
        self.chat_area.see(tk.END)


if __name__ == "__main__":
    root = tk.Tk()
    app = CyberChatTerminal(root)
    if app.connected:
        root.mainloop()